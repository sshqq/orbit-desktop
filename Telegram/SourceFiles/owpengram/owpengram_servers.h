/*
This file is part of Telegram Desktop,
the official desktop application for the Telegram messaging service.

For license and copyright information please follow this link:
https://github.com/telegramdesktop/tdesktop/blob/master/LEGAL
*/
#pragma once

#include <QtCore/QString>

namespace Main {
class Account;
} // namespace Main

namespace MTP {
class Config;
} // namespace MTP

namespace Owpengram {

// The app talks to exactly one server. There is no API to list, add, pick
// or edit servers: the endpoint and the key are compiled in, and anything
// saved on disk is overridden by them on every start.
struct Server {
	QString name;
	QString host;
	int port = 0;
	int mainDcId = 0;
};

[[nodiscard]] const Server &OrbitServer();

void ApplyServerToConfig(not_null<MTP::Config*> config);
void ApplyServerToAccount(not_null<Main::Account*> account);

// Scopes per-server local state (recent custom emoji, session unique ids).
[[nodiscard]] QString ServerScopeKey();

} // namespace Owpengram
