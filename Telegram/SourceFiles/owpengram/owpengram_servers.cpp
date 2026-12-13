/*
This file is part of Telegram Desktop,
the official desktop application for the Telegram messaging service.

For license and copyright information please follow this link:
https://github.com/telegramdesktop/tdesktop/blob/master/LEGAL
*/
#include "owpengram/owpengram_servers.h"

#include "main/main_account.h"
#include "mtproto/details/mtproto_server_time.h"
#include "mtproto/mtp_instance.h"
#include "mtproto/mtproto_config.h"
#include "mtproto/mtproto_dc_options.h"

namespace Owpengram {
namespace {

const auto kOrbitHost = u"162.35.161.106"_q;
constexpr auto kOrbitPort = 2398;
constexpr auto kOrbitDcId = 2;

// Published at https://web.getorbit.click/owpengram/server-info
const auto kOrbitRsaPublicKey = u"\
-----BEGIN RSA PUBLIC KEY-----\n\
MIIBCgKCAQEAt13t9FJGJL+Olnv7/KPMvpNwMmV99HITIglVLbpvWH1Hc0UiyK/C\n\
j0PIGPq4QQJwedZ1UtEIhYg+TCjomGhXm1A8ZPsU+y2LvJfd1RTFDcHOXswF+rIN\n\
lolk33qFPaeADT0mE1nHgHY/68FqLSTgABu+o0D8CGBXa1npywYYOAC4wg/cKLG0\n\
QM4RP83fwVvrdL7ThmREnLP283oG5V7JCN0TdQQWor2a1X9h0/t8vucP8mUyOysQ\n\
Ml5AVleS4flsILU9JOeJtMl43gZzrm9hUaJbYOCcwrQRxZweMUovoIZnwSjPKekj\n\
85+zhg9RJJi6eZLOceva+kxqIgzEsMsBmQIDAQAB\n\
-----END RSA PUBLIC KEY-----"_q;

// One physical machine serves every dc_id a file or a migration may name.
constexpr auto kPublishedDcs = 5;

void ApplyServerToDcOptions(not_null<MTP::DcOptions*> options) {
	const auto &server = OrbitServer();
	const auto flags = MTPDdcOption::Flag::f_static
		| MTPDdcOption::Flag::f_tcpo_only;
	auto list = QVector<MTPDcOption>();
	list.reserve(kPublishedDcs);
	for (auto dcId = 1; dcId <= kPublishedDcs; ++dcId) {
		list.push_back(MTP_dcOption(
			MTP_flags(flags),
			MTP_int(dcId),
			MTP_string(server.host),
			MTP_int(server.port),
			MTPbytes()));
	}
	options->setOptionsLocked(false);
	options->setPublicKeysFromPem(kOrbitRsaPublicKey);
	options->setFromList(MTP_vector<MTPDcOption>(std::move(list)));
	options->setOptionsLocked(true);
}

} // namespace

const Server &OrbitServer() {
	static const auto result = Server{
		.name = u"Orbit"_q,
		.host = kOrbitHost,
		.port = kOrbitPort,
		.mainDcId = kOrbitDcId,
	};
	return result;
}

void ApplyServerToConfig(not_null<MTP::Config*> config) {
	ApplyServerToDcOptions(&config->dcOptions());
}

void ApplyServerToAccount(not_null<Main::Account*> account) {
	auto &mtp = account->mtp();
	const auto dcId = MTP::DcId(OrbitServer().mainDcId);
	MTP::details::SetServerTimeTrusted(&mtp, true);
	ApplyServerToDcOptions(&mtp.dcOptions());
	mtp.setMainDcId(dcId);
	mtp.reInitConnection(dcId);
}

QString ServerScopeKey() {
	return u"orbit"_q;
}

} // namespace Owpengram
