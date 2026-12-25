-- Recon: log each script-variable id looked up (ov3 020936B4 / 020936DC / 02093744, r0 = id) with its caller.
local seen = {}
local function hook(kind)
  return function()
    local id, lr = memory.getregister("arm9.r0"), memory.getregister("arm9.r14")
    local k = string.format("%s %04X lr %08X", kind, id, lr)
    if not seen[k] then
      seen[k] = true
      L.log("VAR " .. k)
    end
  end
end
L.on_exec(0x020936B4, hook("a"))
L.on_exec(0x020936DC, hook("b"))
L.on_exec(0x02093744, hook("c"))
