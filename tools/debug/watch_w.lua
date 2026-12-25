-- Log PC/LR of writes to LO..HI (--var LO=.. --var HI=..), at most 40 distinct sites.
local seen, n = {}, 0
L.on_write(LO, HI, function(addr)
  local pc = memory.getregister("arm9.r15")
  local lr = memory.getregister("arm9.r14")
  local k = string.format("%08X %08X", pc, lr)
  if not seen[k] and n < 40 then
    seen[k] = true
    n = n + 1
    L.log(string.format("W %08X pc %08X lr %08X r0 %08X r1 %08X", addr or 0, pc, lr,
      memory.getregister("arm9.r0"), memory.getregister("arm9.r1")))
  end
end)
