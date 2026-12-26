-- Bulk string viewer (tools/debug/viewall.py): when the command post of mission 1 fetches its line (station_01, index 37),
-- hand the game the text of file VIEW_JOB instead: many script lines joined, each padded to whole 3-row pages. The box
-- stops for a key after every page, so each stop is one page of one line: shoot it, log the glyphs drawn, press a.
-- VIEW_JOB: line 1 = the text in hex, line 2 = the number of glyphs of each page. Holding b types three times as fast.
-- Getter ov0 02046AD8(reader, index, part); at 02046B8C r10 = string start, r4 = end, r5 = part, r6 = index.
-- Glyph drawer ov0 020468DC: r3 = glyph, sp = x; sp+0x24 = return address, 020B18BC for typed dialogue.
local BUF = 0x023C0000
local job = io.open(ROOT .. VIEW_JOB)
local hex, want = job:read("*l"), {}
for n in job:read("*l"):gmatch("%d+") do want[#want + 1] = tonumber(n) end
local on, page, frame, last, glyphs, shoot_at = false, 1, 0, 0, {}, nil

-- Faster typing, in RAM only: ov3 0207F7A4 calls a script task's state (blx r1, r6 = task) once a tick; send the two text
-- states (02087568 next letter, 020880CC scroll) through a loop that runs them up to 8 times, as long as the state stays the
-- same: a letter queued before a scroll must be drawn first, or it lands a row too low. (A patched instruction there has no effect: the JIT keeps its compiled copy.)
local CAVE = 0x023BE000
local CODE = {0xE92D4030, 0xE3A04008, 0xE5965000, 0xE1A00006, 0xE12FFF35, 0xE2544001, 0x08BD8030, 0xE1D602B4, 0xE3100902,
  0x08BD8030, 0xE5961000, 0xE1510005, 0x0AFFFFF5, 0xE8BD8030}
L.on_exec(0x0207F7A4, function()
  local state = memory.getregister("arm9.r1")
  if not on or state ~= 0x02087568 and state ~= 0x020880CC then return end
  if memory.readdword(CAVE) ~= CODE[1] then
    for i, w in ipairs(CODE) do memory.writedword(CAVE + 4 * i - 4, w) end
  end
  memory.setregister("arm9.r1", CAVE)
end)

L.on_exec(0x02046B8C, function()
  local r = memory.getregister
  if on or r("arm9.r5") ~= 0 or r("arm9.r6") ~= 37 then return end
  on, last = true, frame
  for i = 1, #hex / 2 do memory.writebyte(BUF + i - 1, tonumber(hex:sub(2 * i - 1, 2 * i), 16)) end
  memory.setregister("arm9.r10", BUF)
  memory.setregister("arm9.r4", BUF + #hex / 2)
end)

L.on_exec(0x020468DC, function()
  local sp = memory.getregister("arm9.r13")
  if memory.readdword(sp + 0x24) ~= 0x020B18BC then return end
  glyphs[#glyphs + 1] = string.format("%X:%d", memory.getregister("arm9.r3"), memory.readword(sp)) -- glyph:x
  last = frame
end)

L.on_frame(function(n)
  frame = n
  if shoot_at then
    if n < shoot_at then return end
    L.shot(string.format("p%03d.png", page))
    L.log("PAGE " .. page .. " " .. table.concat(glyphs, ",") .. " " .. n)
    L.skip_render(true)
    if page == #want then L.stop() return end
    shoot_at, glyphs, page, last = nil, {}, page + 1, n
    L.press("-", 4)
    L.press("a", 4)
    L.press("-", 4)
  elseif #glyphs >= want[page] or on and n - last > 200 then -- 200: fewer glyphs than wanted, shoot what is there
    L.skip_render(false)
    shoot_at = n + 6
  elseif L.route_done() then
    if on then L.press("b", 1) else L.press("a", 6) L.press("-", 90) end
  end
end)
