-- Recon: who draws on each text surface that is not the 240 px message bar:
-- "SURF <width>x<height> obj <address> <its first words> stack <code addresses>" (glyph drawer 020468DC, r4 = object).
local seen = {}
L.on_exec(0x020468DC, function()
  local o, sp = memory.getregister("arm9.r4"), memory.getregister("arm9.r13")
  if o < 0x02000000 or o >= 0x02400000 then return end
  local w, h = memory.readword(o + 0xC), memory.readword(o + 0xE)
  if w == 240 or w ~= memory.getregister("arm9.r2") * 8 or seen[o] then return end
  seen[o] = true
  local stack, words = {}, {}
  for i = 0, 400 do
    local v = memory.readdword(sp + 4 * i)
    if v >= 0x0204D000 and v < 0x02230000 and v % 4 == 0 and #stack < 26
      and math.floor(memory.readdword(v - 4) / 0x1000000) % 16 == 11 then
      stack[#stack + 1] = string.format("%07X", v)
    end
  end
  for i = 0, 5 do words[#words + 1] = string.format("%08X", memory.readdword(o + 4 * i)) end
  L.log(string.format("SURF %dx%d obj %08X %s stack %s", w, h, o, table.concat(words, " "), table.concat(stack, " ")))
end)
