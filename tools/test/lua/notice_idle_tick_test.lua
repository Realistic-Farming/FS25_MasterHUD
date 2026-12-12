-- MH-T1 (idle path): the per-frame notice tick must not run the blocked check
-- (closure + pcall of g_gui calls) while no notice is waiting.
--
--!load: src/Logger.lua, src/OverlayRenderer.lua, src/NoticeQueue.lua, src/MasterHUD.lua

local guiCalls, shown = 0, {}
g_gui = {
  getIsGuiVisible = function() guiCalls = guiCalls + 1; return false end,
  getIsDialogVisible = function() guiCalls = guiCalls + 1; return false end,
}
g_currentMission = {
  environment = { currentDay = 3 },
  addIngameNotification = function(_, _t, text) shown[#shown + 1] = text end,
}

local hud = MasterHUD.new()
local q = hud.notices

-- I1: 600 idle frames through the real mission tick (MasterHUD:update) touch the gui zero times.
for _ = 1, 600 do hud:update(16) end
T.eq("I1 idle frames make no g_gui call", guiCalls, 0)

-- I2: a posted notice still surfaces on the next tick.
T.ok("I2 post accepted", hud:postNotice({ text = "hello", topic = "a" }) == true)
hud:update(16)
T.eq("I2 notice surfaced", #shown, 1)
T.ok("I2 blocked check ran for the waiting notice", guiCalls > 0)

-- I3: a waiting notice is still held while a menu is up, and shown after it closes.
local menuOpen = true
g_gui.getIsGuiVisible = function() return menuOpen end
for _ = 1, 600 do hud:update(16) end  -- clears show window and gap
hud:postNotice({ text = "later", topic = "b" })
for _ = 1, 50 do hud:update(16) end
T.eq("I3 held while menu open", #shown, 1)
menuOpen = false
hud:update(16)
T.eq("I3 shown after menu closes", #shown, 2)

-- I4: blocked by hide toggle still holds; empty queue stays quiet under every block state.
hud.hudsHidden = true
for _ = 1, 600 do hud:update(16) end
hud:postNotice({ text = "third", topic = "c" })
for _ = 1, 50 do hud:update(16) end
T.eq("I4 held while suite HUDs hidden", #shown, 2)
hud.hudsHidden = false
hud:update(16)
T.eq("I4 shown after unhide", #shown, 3)

-- I5: status still reports the blocked flag with an empty queue.
menuOpen = true
T.eq("I5 getStatus blocked", q:getStatus().blocked, true)

-- I6: two waiting notices surface oldest first, one at a time, each held for SHOW_MS then a gap.
menuOpen = false
for _ = 1, 1000 do hud:update(16) end  -- let everything settle
local before = #shown
hud:postNotice({ text = "first", topic = "d" })
hud:postNotice({ text = "second", topic = "e" })
hud:update(16)
T.eq("I6 one surfaced on first tick", #shown, before + 1)
T.eq("I6 oldest first", shown[#shown], "first")
for _ = 1, 100 do hud:update(16) end   -- 1.6 s, well inside SHOW_MS
T.eq("I6 second waits while first holds the line", #shown, before + 1)
for _ = 1, 600 do hud:update(16) end   -- past SHOW_MS + GAP_MS
T.eq("I6 second surfaced afterwards", shown[#shown], "second")
