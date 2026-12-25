-- Battle cheat: units FIRST..LAST whose other body field still reads MAX get body field OFF held at 1.
-- Unit table: 0x0228CFC0, stride 0xFC, u16 current body HP at +0 (OFF=0), max at +2 (OFF=2). OFF=0 kills on the next
-- hit; go_over's recorded route was made with OFF=2 (the players still die). The MAX check keeps it off other data.
L.on_frame(function()
  for i = FIRST, LAST do
    local a = 0x0228CFC0 + i * 0xFC
    if memory.readword(a + 2 - OFF) == MAX and memory.readword(a + OFF) > 1 then memory.writeword(a + OFF, 1) end
  end
end)
