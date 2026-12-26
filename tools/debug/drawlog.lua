-- Log every text run the game draws: "DRAW <frame> <surface> <its width>x<height> <x0> <y> <x1> <caller LR> <glyph hex,...>".
-- Glyph drawer ov0 020468DC(font, surface, width in tiles, glyph; sp: x, y, ...), called by the wrapper ov3 020B0914,
-- whose return address (the window code) is at sp+0x24. x1 = the end of the last glyph (no spacing). Read it with
-- tools/debug/textmap.py. Repeated identical runs are logged once.
local font_w, run, seen, frame = {}, nil, {}, 0

local function width(font, g)
  if not font_w[g] then
    local o = memory.readdword(font + 0x10C + 4 * g)
    font_w[g] = o == 0 and 0 or memory.readbyte(font + o)
  end
  return font_w[g]
end

local function flush()
  if run then
    local s = string.format("%08X %dx%d %d %d %d %08X %s", run.surf, run.w, run.h, run.x0, run.y, run.x1, run.lr,
      table.concat(run.g, ","))
    if not seen[s] then
      seen[s] = true
      L.log("DRAW " .. run.frame .. " " .. s)
    end
  end
  run = nil
end

L.on_exec(0x020468DC, function()
  local r, sp = memory.getregister, memory.getregister("arm9.r13")
  local font, surf, w, g = memory.readdword(r("arm9.r0") + 4), r("arm9.r1"), r("arm9.r2") * 8, r("arm9.r3")
  if font == 0 or g >= 1830 then return end
  local x, y, lr = memory.readword(sp), memory.readword(sp + 4), memory.readdword(sp + 0x24)
  -- a gap over 12 px on the same row is another field
  if not run or run.surf ~= surf or run.y ~= y or run.lr ~= lr or x < run.x1 or x > run.x1 + 12 then
    flush()
    -- r4 = the surface object: width and height in px at +0xC and +0xE
    local o, h = r("arm9.r4"), 0
    if o >= 0x02000000 and o < 0x02400000 and memory.readword(o + 0xC) == w then h = memory.readword(o + 0xE) end
    run = {surf = surf, w = w, h = h, x0 = x, y = y, lr = lr, g = {}, frame = frame}
  end
  run.g[#run.g + 1] = string.format("%X", g)
  run.x1 = x + width(font, g)
end)

L.on_frame(function(n)
  frame = n
  if n % 30 == 0 then flush() end
end)
