-- Show script texts in a box of their own (terrain panel, answer list): while the route opens that box, hand the game the
-- texts of SWAP_JOB in turn whenever it fetches a new message SWAP_FROM..SWAP_TO (every SWAP_STEP) of the file with
-- SWAP_COUNT messages.
-- SWAP_JOB: one "<id> <hex>" per line. The log says which text went where. Set by tools/debug/swap.py.
-- Getter: docs/re/save.md, Messages at run time.
local items = {}
for line in io.lines(ROOT .. SWAP_JOB) do
  local id, hex = line:match("^(%S+) (%x+)$")
  items[#items + 1] = {id, hex}
end
local BUF, file, slot, used = 0x023C0000, 0, {}, 0

L.on_exec(0x02046AD8, function() file = memory.readdword(memory.getregister("arm9.r0") + 4) end)
L.on_exec(0x02046B8C, function()
  local index = memory.getregister("arm9.r6")
  if memory.getregister("arm9.r5") ~= 0 or index < SWAP_FROM or index > SWAP_TO
    or (index - SWAP_FROM) % SWAP_STEP ~= 0 then return end
  if math.floor(memory.readdword(file + 8) / 256) % 65536 ~= SWAP_COUNT then return end
  if not slot[index] then -- the same message fetched twice (measured, then drawn) stays the same text
    if used >= #items then return end
    used = used + 1
    slot[index] = used
    L.log("SWAP " .. items[used][1] .. " for " .. index)
  end
  local buf, hex = BUF + 0x400 * slot[index], items[slot[index]][2]
  for i = 1, #hex / 2 do memory.writebyte(buf + i - 1, tonumber(hex:sub(2 * i - 1, 2 * i), 16)) end
  memory.setregister("arm9.r10", buf)
  memory.setregister("arm9.r4", buf + #hex / 2)
end)
