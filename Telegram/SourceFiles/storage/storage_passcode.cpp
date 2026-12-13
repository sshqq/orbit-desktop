/*
This file is part of Telegram Desktop,
the official desktop application for the Telegram messaging service.

For license and copyright information please follow this link:
https://github.com/telegramdesktop/tdesktop/blob/master/LEGAL
*/
#include "storage/storage_passcode.h"

#include "base/openssl_help.h"
#include "base/weak_ptr.h"
#include "core/application.h"
#include "core/core_settings.h"
#include "main/main_domain.h"

namespace Storage {
namespace {

[[nodiscard]] QByteArray Utf8Copy(const SecureBytes &bytes) {
	return QByteArray(
		reinterpret_cast<const char*>(bytes.span().data()),
		bytes.size());
}

void Cleanse(QByteArray &bytes) {
	if (!bytes.isEmpty()) {
		OPENSSL_cleanse(bytes.data(), bytes.size());
	}
}

struct LocalPasscodeChangeJob {
	PasscodeDerivation proof;
	PasscodeDerivation keyData;

	void run() {
		proof.run();
		keyData.run();
	}
};

} // namespace

SecureBytes::SecureBytes(int size)
: _bytes(std::max(size, 0), char(0)) {
}

SecureBytes::SecureBytes(bytes::const_span data)
: _bytes(reinterpret_cast<const char*>(data.data()), data.size()) {
}

SecureBytes::SecureBytes(const QByteArray &data)
: _bytes(data.constData(), data.size()) {
}

SecureBytes::SecureBytes(SecureBytes &&other) noexcept
: _bytes(base::take(other._bytes)) {
}

SecureBytes &SecureBytes::operator=(SecureBytes &&other) noexcept {
	if (this != &other) {
		clear();
		_bytes = base::take(other._bytes);
	}
	return *this;
}

SecureBytes::~SecureBytes() {
	clear();
}

SecureBytes SecureBytes::copy() const {
	return SecureBytes(_bytes);
}

bytes::const_span SecureBytes::span() const {
	return bytes::make_span(_bytes);
}

bytes::span SecureBytes::span() {
	return bytes::make_detached_span(_bytes);
}

int SecureBytes::size() const {
	return int(_bytes.size());
}

bool SecureBytes::empty() const {
	return _bytes.isEmpty();
}

void SecureBytes::clear() {
	if (!_bytes.isEmpty()) {
		OPENSSL_cleanse(_bytes.data(), _bytes.size());
	}
	_bytes = QByteArray();
}

void MintVerificationOnWorker(
		not_null<QObject*> guard,
		const SecureBytes &passcode,
		Fn<void(std::optional<PasscodeVerification>)> done) {
	auto utf8 = Utf8Copy(passcode);
	const auto cleanse = gsl::finally([&] { Cleanse(utf8); });
	const auto &local = Core::App().domain().local();
	DeriveOnWorker(local.prepareOpen(utf8), crl::guard(guard, [done](
			PasscodeDerivation &&derived) {
		auto &local = Core::App().domain().local();
		done(local.verifyPasscode(std::move(derived)));
	}));
}

void ChangeLocalPasscode(
		not_null<QObject*> guard,
		const SecureBytes &current,
		const QByteArray &updated,
		Fn<void(LocalPasscodeChangeResult)> done) {
	using Result = LocalPasscodeChangeResult;
	const auto domain = base::make_weak(&Core::App().domain());
	const auto &local = domain->local();
	auto utf8 = Utf8Copy(current);
	const auto cleanse = gsl::finally([&] { Cleanse(utf8); });
	auto job = LocalPasscodeChangeJob{
		.proof = local.prepareOpen(utf8),
		.keyData = local.prepareNewWrap(updated),
	};
	const auto weak = QPointer<QObject>(guard.get());
	DeriveOnWorker(
		std::move(job),
		crl::guard(guard.get(), [=](LocalPasscodeChangeJob &&job) {
			if (!domain) {
				return;
			}
			auto &local = domain->local();
			const auto verification = local.verifyPasscode(
				std::move(job.proof));
			if (!verification) {
				done(Result::Stale);
				return;
			}
			cSetPasscodeBadTries(0);
			const auto written = local.setPasscode(
				std::move(job.keyData),
				*verification);
			const auto result = (written == SetPasscodeResult::Success)
				? Result::Done
				: (written == SetPasscodeResult::NeedsVerification)
				? Result::Stale
				: Result::Failed;
			if (result == Result::Done) {
				Core::App().localPasscodeChanged();
			}
			if (weak) {
				done(result);
			}
		}));
}

void DropUnusedPasscode() {
	auto &local = Core::App().domain().local();
	if (!local.hasPasscode() || local.appLockEnabled()) {
		return;
	}
	local.clearPasscodeAfterReset();
	if (local.hasPasscode()) {
		LOG(("App Error: could not remove the unused passcode."));
		return;
	}
	Core::App().settings().setSystemUnlockEnabled(false);
	Core::App().saveSettingsDelayed();
	Core::App().localPasscodeChanged();
}

} // namespace Storage
