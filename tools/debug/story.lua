-- Play another story script in place of the first one a go_* route starts: --var STORY=46 (mission index) and
-- STORY_PART=0..5 (row of the script table 02100304). STORY_KIND=8 waits for the first script of that kind: 6 = before
-- the battle's map is up, 8 = the talk on it. Without the vars it only logs.
-- 0207FECC(kind, ..) in ov3 starts a mission's script: r8 = kind, row = kind >> 1, mission = the halfword at r0. Only kind 0
-- loads the mission's overlays (22-33 and 34-45, mission / 5 each), so the first call passes the load as kind 0.
local row, at, mission
L.on_exec(0x0207FEE4, function()
  local kind = memory.getregister("arm9.r8")
  L.log(string.format("STORY kind %d", kind))
  if not STORY or mission or kind ~= (STORY_KIND or kind) then return end
  row, at = STORY_PART or math.floor(kind / 2), memory.getregister("arm9.r0")
  mission = memory.readword(at)
  memory.writeword(at, STORY)
  memory.setregister("arm9.r8", 0)
end)
L.on_exec(0x0207FF18, function()
  if not row then return end
  memory.setregister("arm9.r8", 2 * row)
  L.log(string.format("STORY %d row %d for mission %d", STORY, row, mission))
  row = nil
end)
-- STORY_CODE='32 00 00 00 00': these script bytes run in the place of the script (opcode table 021009B0).
local code
L.on_exec(0x0207FF28, function()
  if not STORY_CODE or code then return end
  code = 0x023BF000
  local at = code
  for b in STORY_CODE:gmatch("%x%x") do
    memory.writebyte(at, tonumber(b, 16))
    at = at + 1
  end
  memory.setregister("arm9.r6", code)
end)
