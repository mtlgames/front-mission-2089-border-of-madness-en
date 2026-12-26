-- Log the game's panics (black screen = it halted itself): message, caller, and the code addresses on the stack.
-- ov0/ov3 code calls 02001140(message) then 02001150; OS_Terminate is 0200D46C's loop.
local done = false
local function report(kind)
  local r = memory.getregister
  local s, p = "", r("arm9.r0")
  if p >= 0x02000000 and p < 0x02400000 then
    for i = 0, 79 do
      local c = memory.readbyte(p + i)
      if c < 32 or c > 126 then break end
      s = s .. string.char(c)
    end
  end
  local stack, sp = {}, r("arm9.r13")
  for i = 0, 255 do
    local w = memory.readdword(sp + 4 * i)
    if w >= 0x02000000 and w < 0x02230000 and w % 4 == 0 then
      local call = memory.readdword(w - 4)
      if math.floor(call / 0x1000000) % 16 == 11 then stack[#stack + 1] = string.format("%08X", w) end
    end
  end
  L.log(string.format("PANIC %s r0=%08X '%s' lr %08X stack %s", kind, p, s, r("arm9.r14"), table.concat(stack, " ")))
end
L.on_exec(0x02001140, function() if not done then done = true; report("assert") end end)
L.on_frame(function(n)
  local pc = memory.getregister("arm9.r15")
  if not done and pc >= 0x0200D180 and pc < 0x0200D1A0 and memory.getregister("arm9.r14") == 0x0200D46C then
    done = true
    report("halt")
  end
end)
