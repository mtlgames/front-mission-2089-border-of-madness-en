-- Battle cheat: every unit but the player's (max body HP 33 in the warped save) is held at 0 HP, so the next actions
-- win the battle. Same unit table as hp.lua, but it moves with the heap: --var BASE=0x.. is any row of it (dump.lua,
-- then search the u16 pair current HP, max HP of an unhurt unit).
L.on_frame(function()
  for i = -20, 20 do
    local a = (BASE or 0x0228CFC0) + i * 0xFC
    local now, max = memory.readword(a), memory.readword(a + 2)
    if max > 33 and max < 1000 and now <= max then memory.writeword(a, 0) end
  end
end)
