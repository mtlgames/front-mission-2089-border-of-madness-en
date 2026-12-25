-- Recon: log PC/LR/registers of the first reads of LO..HI (--var LO=.. --var HI=..), 30 distinct sites.
local seen, n = {}, 0
L.on_read(LO, HI, function(addr)
  local pc, lr = memory.getregister("arm9.r15"), memory.getregister("arm9.r14")
  local k = string.format("%08X %08X", pc, lr)
  if not seen[k] and n < 30 then
    seen[k] = true
    n = n + 1
    local r = {}
    for i = 0, 3 do r[#r + 1] = string.format("%08X", memory.getregister("arm9.r" .. i)) end
    L.log(string.format("R %08X pc %08X lr %08X %s", addr or 0, pc, lr, table.concat(r, " ")))
  end
end)
