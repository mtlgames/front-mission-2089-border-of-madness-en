-- Fix the battle RNG seed so go_over's inputs replay: ov3 02094DF8 stores the clock-based seed
-- (str r1,[r0]); patch it to str pc,[r0] whenever that overlay is loaded.
L.on_frame(function()
  if memory.readdword(0x02094DF8) == 0xE5801000 then memory.writedword(0x02094DF8, 0xE580F000) end
end)
