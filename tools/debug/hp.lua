-- Battle cheat for go_over: units whose max body HP is 33 (mission 26's two player wanzers) are held at 0, so the
-- next action ends in GAME OVER. Unit table stride 0xFC, u16 current body HP at +0, max at +2. The table is on the
-- heap and moves a little with the text's size (0x0228CFC0 on one build, +0x10 on the next), so it is looked up:
-- the first two units are both the players' at full 33/33.
local base
local function full(a) return memory.readword(a) == 33 and memory.readword(a + 2) == 33 end
L.on_frame(function()
  if not base then
    for a = 0x0228CF00, 0x0228D100, 4 do
      if full(a) and full(a + 0xFC) then base = a; L.log(string.format("UNITS %08X", a)); break end
    end
    return
  end
  for i = 0, 31 do
    local a = base + i * 0xFC
    if memory.readword(a + 2) == 33 then memory.writeword(a, 0) end
  end
end)
