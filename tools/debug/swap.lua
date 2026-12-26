-- Show script texts in a box of their own (terrain panel, answer list): from a savestate where that box is one key press
-- away, press SWAP_KEYS in turn, and hand the game the next text of SWAP_JOB whenever it fetches message SWAP_FROM..SWAP_TO
-- of the file with SWAP_COUNT messages. One shot per step after SWAP_GAP frames: s001.png ...; the log says which text.
-- SWAP_JOB: one "<id> <hex>" per line. SWAP_PER = texts per step (an answer list fetches all its rows at once).
-- Set by tools/debug/swap.py. Getter: docs/re/save.md, Messages at run time.
local items = {}
for line in io.lines(ROOT .. SWAP_JOB) do
  local id, hex = line:match("^(%S+) (%x+)$")
  items[#items + 1] = {id, hex}
end
local BUF, file, step, slot, used, start = 0x023C0000, 0, 0, {}, 0, 0

L.on_exec(0x02046AD8, function() file = memory.readdword(memory.getregister("arm9.r0") + 4) end)
L.on_exec(0x02046B8C, function()
  local index = memory.getregister("arm9.r6")
  if step == 0 or memory.getregister("arm9.r5") ~= 0 or index < SWAP_FROM or index > SWAP_TO then return end
  if math.floor(memory.readdword(file + 8) / 256) % 65536 ~= SWAP_COUNT then return end
  if not slot[index] then -- the same message fetched twice in one step (measured, then drawn) stays the same text
    if used >= SWAP_PER then return end
    used = used + 1
    slot[index] = used
  end
  local item = items[(step - 1) * SWAP_PER + slot[index]]
  if not item then return end
  local buf, hex = BUF + 0x400 * slot[index], item[2]
  for i = 1, #hex / 2 do memory.writebyte(buf + i - 1, tonumber(hex:sub(2 * i - 1, 2 * i), 16)) end
  memory.setregister("arm9.r10", buf)
  memory.setregister("arm9.r4", buf + #hex / 2)
  L.log("SWAP " .. step .. " " .. item[1] .. " for " .. index)
end)

local keys = {}
for k in SWAP_KEYS:gmatch("[^;]+") do keys[#keys + 1] = k end
L.on_frame(function(n)
  if n < 5 then return end
  if step > 0 and n - start == SWAP_GAP - 6 then L.skip_render(false) end
  if step == 0 or n - start >= SWAP_GAP then
    if step > 0 then
      L.shot(string.format("s%03d.png", step))
      L.skip_render(true)
    end
    if step * SWAP_PER >= #items then L.stop() return end
    step, slot, used, start = step + 1, {}, 0, n
    for k in keys[(step - 1) % #keys + 1]:gmatch("%S+") do -- "b a" = two presses in one step
      L.press(k, 6)
      L.press("-", SWAP_WAIT or 24)
    end
  end
end)
