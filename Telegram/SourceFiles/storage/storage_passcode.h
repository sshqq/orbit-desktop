/*
This file is part of Telegram Desktop,
the official desktop application for the Telegram messaging service.

For license and copyright information please follow this link:
https://github.com/telegramdesktop/tdesktop/blob/master/LEGAL
*/
#pragma once

#include "base/bytes.h"
#include "storage/storage_domain.h"

namespace Storage {

// A QByteArray shares its storage implicitly, so a copy of key material or
// plaintext would survive any cleanse of the original. This buffer copies on
// construction, is move-only, and wipes its bytes with OPENSSL_cleanse on
// clear(), on destruction and when it is moved from.
class SecureBytes final {
public:
	SecureBytes() = default;
	explicit SecureBytes(int size);
	explicit SecureBytes(bytes::const_span data);
	explicit SecureBytes(const QByteArray &data);
	SecureBytes(SecureBytes &&other) noexcept;
	SecureBytes &operator=(SecureBytes &&other) noexcept;
	~SecureBytes();

	[[nodiscard]] SecureBytes copy() const;
	[[nodiscard]] bytes::const_span span() const;
	[[nodiscard]] bytes::span span();
	[[nodiscard]] int size() const;
	[[nodiscard]] bool empty() const;
	void clear();

private:
	QByteArray _bytes;

};

// Mints the proof a key_data write asks for from the bytes the caller holds,
// with the derivation on the worker. Nothing is minted and done is never
// called if the guard is destroyed before the derivation answers.
void MintVerificationOnWorker(
	not_null<QObject*> guard,
	const SecureBytes &passcode,
	Fn<void(std::optional<PasscodeVerification>)> done);

enum class LocalPasscodeChangeResult {
	Done,
	Stale,
	Failed,
};

// Derives the checked key_data inputs on the worker and writes key_data on
// the main thread. done is skipped if the guard was destroyed.
void ChangeLocalPasscode(
	not_null<QObject*> guard,
	const SecureBytes &current,
	const QByteArray &updated,
	Fn<void(LocalPasscodeChangeResult)> done);

// Removes a passcode that doesn't lock the application.
void DropUnusedPasscode();

} // namespace Storage
