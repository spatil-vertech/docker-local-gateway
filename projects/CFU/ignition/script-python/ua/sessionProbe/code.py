# =====================================================================
# Project Library script:  ua/sessionProbe
# Ignition 8.3 - Perspective session classification probe (spike only)
#
# Classifies every live Perspective session as:
#	ACTIVE   - user interacted within INACTIVE_AFTER_MS
#	INACTIVE - session still communicating, but no interaction recently
#	           (or no lastActivity recorded yet)
#	STALE    - no gateway communication for STALE_AFTER_MS
#	           (timed out / waiting for cleanup)
#
# Why two parts:
#	system.perspective.getSessionInfo() does NOT return lastActivity.
#	It only gives lastComm, which advances on background traffic
#	(bindings, heartbeats), not on human interaction. So each session
#	pushes its own lastActivity into a gateway-wide store through a
#	change script, and the timer reads that store.
# =====================================================================

LOGGER = system.util.getLogger("UA.SessionProbe")

INACTIVE_AFTER_MS = 5 * 60 * 1000	# no user interaction this long -> INACTIVE
STALE_AFTER_MS = 60 * 1000			# no gateway comms this long -> STALE (match project Session Timeout)
STORE_KEY = "UA_lastActivity"		# key in system.util.globals: {sessionId: epochMillis}


def _store():
	return system.util.globals.setdefault(STORE_KEY, {})


def _toMillis(value):
	"""lastActivity may arrive as a Date or as a string, depending on how it is read."""
	if value is None:
		return None
	try:
		return system.date.toMillis(value)
	except:
		pass
	for fmt in ("yyyy-MM-dd'T'HH:mm:ss.SSSXXX", "yyyy-MM-dd'T'HH:mm:ssXXX", "yyyy-MM-dd HH:mm:ss"):
		try:
			return system.date.toMillis(system.date.parse(str(value), fmt))
		except:
			pass
	LOGGER.warnf("Could not parse lastActivity value '%s' (%s)", value, type(value))
	return None


def recordActivity(sessionId, lastActivity):
	"""Called from the session.props.lastActivity change script."""
	millis = _toMillis(lastActivity)
	if millis is not None:
		_store()[sessionId] = millis
		LOGGER.infof("ACTIVITY id=%s at=%s", sessionId, millis)	


def forgetSession(sessionId):
	"""Optional: call from the Perspective Session Shutdown event."""
	_store().pop(sessionId, None)


def run():
	"""Called from the gateway timer event."""
	store = _store()
	t0 = system.date.now()
	sessions = system.perspective.getSessionInfo()
	nowMs = system.date.toMillis(system.date.now())
	callMs = nowMs - system.date.toMillis(t0)

	buckets = {"ACTIVE": [], "INACTIVE": [], "STALE": []}
	liveIds = set()
	projects = set()

	for s in sessions:
		if s["sessionScope"] == "designer":
			continue

		sid = s["id"]
		liveIds.add(sid)
		projects.add(s["project"])

		lastComm = s["lastComm"]
		lastActMs = store.get(sid)
		idleMs = (nowMs - lastActMs) if lastActMs is not None else None

		if lastComm >= STALE_AFTER_MS:
			state = "STALE"
		elif idleMs is not None and idleMs < INACTIVE_AFTER_MS:
			state = "ACTIVE"
		else:
			state = "INACTIVE"

		buckets[state].append({
			"id": sid,
			"user": s["username"],
			"project": s["project"],
			"scope": s["sessionScope"],
			"lastCommMs": lastComm,
			"idleMs": idleMs,
			"uptimeMs": s["uptime"],
			"pages": s["activePages"],
		})

	# Drop store entries for sessions that no longer enumerate
	for sid in list(store.keys()):
		if sid not in liveIds:
			store.pop(sid, None)

	LOGGER.infof(
		"SAMPLE total=%d active=%d inactive=%d stale=%d projects=%s getSessionInfoMs=%d",
		len(liveIds), len(buckets["ACTIVE"]), len(buckets["INACTIVE"]), len(buckets["STALE"]),
		sorted(projects), callMs
	)

	for state in ("ACTIVE", "INACTIVE", "STALE"):
		for r in buckets[state]:
			LOGGER.infof(
				"  %-8s id=%s user=%s project=%s scope=%s idleMs=%s lastCommMs=%s uptimeMs=%s pages=%s",
				state, r["id"], r["user"], r["project"], r["scope"],
				r["idleMs"] if r["idleMs"] is not None else "n/a",
				r["lastCommMs"], r["uptimeMs"], r["pages"]
			)