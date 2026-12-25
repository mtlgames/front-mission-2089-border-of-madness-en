-- Recon for a black screen: log setMapNo calls and sample the ARM9 PC/LR every 500 frames.
L.on_exec(0x0206ED98, function()
  L.log("MAP " .. memory.getregister("arm9.r1"))
end)
L.on_frame(function(n)
  if n % 500 == 0 then
    L.log(string.format("PC %d %08X %08X", n, memory.getregister("arm9.r15"), memory.getregister("arm9.r14")))
  end
end)
