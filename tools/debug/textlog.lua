-- Log every message the game fetches: "MSG <file size> <message count> <index> <part> <caller LR>".
-- Getter ov0 02046AD8(reader, index, part); [reader+4] = the .msg file in RAM (docs/re/save.md, Messages at run time).
local seen = {}
L.on_exec(0x02046AD8, function()
  local file = memory.readdword(memory.getregister("arm9.r0") + 4)
  local s = string.format("MSG %d %d %d %d %08X", memory.readdword(file + 12), memory.readdword(file + 8) / 256 % 65536,
    memory.getregister("arm9.r1"), memory.getregister("arm9.r2"), memory.getregister("arm9.r14"))
  if not seen[s] then
    seen[s] = true
    L.log(s)
  end
end)
