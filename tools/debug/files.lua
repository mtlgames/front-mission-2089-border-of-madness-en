-- Log every file the game opens by path ("FILE <path> <frame>"), and swap files: --var FILE_SWAP="'from=to from=to'" replaces the
-- text "from" in a path, so one scene can show any picture of the same kind (tools/debug/pics.py).
-- Hook: inside the SDK's path lookup (02004CBC), where r7 = the path without "rom:" and the leading slash.
local BUF, slot, now, seen, swaps = 0x023BF000, 0, 0, {}, {}
for from, to in (FILE_SWAP or ""):gmatch("(%S+)=(%S+)") do swaps[#swaps + 1] = {from, to} end
L.on_exec(0x02004DAC, function()
  local at, s = memory.getregister("arm9.r7"), {}
  for i = 0, 127 do
    local c = memory.readbyte(at + i)
    if c == 0 then break end
    s[#s + 1] = string.char(c)
  end
  local path = table.concat(s)
  local new = path
  for _, p in ipairs(swaps) do
    local a, b = new:find(p[1], 1, true)
    if a then new = new:sub(1, a - 1) .. p[2] .. new:sub(b + 1) end
  end
  if new ~= path then
    slot = (slot + 1) % 8
    for i = 1, #new do memory.writebyte(BUF + slot * 128 + i - 1, new:byte(i)) end
    memory.writebyte(BUF + slot * 128 + #new, 0)
    memory.setregister("arm9.r7", BUF + slot * 128)
  end
  if not seen[path] then
    seen[path] = true
    L.log("FILE " .. path .. " " .. now .. (new ~= path and " -> " .. new or ""))
  end
end)
L.on_frame(function(n) now = n end)
