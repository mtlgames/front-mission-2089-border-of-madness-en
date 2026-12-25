-- Recon: log every save CRC call (ov11 021FA780: r0 = data, r1 = size) and dump the data.
local n = 0
L.on_exec(0x021FA780, function()
  local p, s = memory.getregister("arm9.r0"), memory.getregister("arm9.r1")
  local t = memory.readbyterange(p, s)
  local h = {}
  for i = 1, s do h[i] = string.format("%02x", t[i]) end
  n = n + 1
  L.log(string.format("CRC %d %08X %X %s", n, p, s, table.concat(h)))
end)
