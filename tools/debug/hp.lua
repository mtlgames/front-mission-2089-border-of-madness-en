-- Battle cheat for go_over: units whose max body HP is 33 (mission 26's two player wanzers) are held at 0, so the
-- next action ends in GAME OVER. Unit table 0x0228CFC0, stride 0xFC, u16 current body HP at +0, max at +2.
L.on_frame(function()
  for i = 0, 31 do
    local a = 0x0228CFC0 + i * 0xFC
    if memory.readword(a + 2) == 33 then memory.writeword(a, 0) end
  end
end)
