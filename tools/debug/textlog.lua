-- Log every message the game fetches: "MSG <file size> <message count> <index> <part> <caller LR>" and, for the main
-- strings, "TEXT <key>": the key of its bytes as in build/strings.tsv (build.text_key), for textcover.py.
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
L.on_exec(0x02046B8C, function() -- r10 = string start, r4 = end, r5 = part
  local from, to, key = memory.getregister("arm9.r10"), memory.getregister("arm9.r4"), 0
  -- L.text exists only under humanqa.py, which needs every fetch to know which string was read last
  if memory.getregister("arm9.r5") ~= 0 or (seen[from] == to and not L.text) or to - from > 4096 then return end
  seen[from] = to
  for i = from, to - 1 do key = (key * 31 + memory.readbyte(i)) % 4294967296 end
  L.log(string.format("TEXT %08X", key))
end)
