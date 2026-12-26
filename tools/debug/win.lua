-- Battle cheat: from frame AT (default 1) every unit but the player's (max body HP 33 in the warped save) is held at
-- 0 HP, so the next actions win the battle. Same unit table as hp.lua.
L.on_frame(function(n)
  if n < (AT or 1) then return end
  for i = 0, 31 do
    local a = 0x0228CFC0 + i * 0xFC
    local max = memory.readword(a + 2)
    if max > 33 and max < 2000 then memory.writeword(a, 0) end
  end
end)
