-- Battle cheat: every unit but the player's (max body HP 33 in the warped save) keeps a full body and has both arms
-- broken: shows whether a mission counts a disabled unit as beaten. A broken part is 0xFFFF; 0 shows "Broken" too, but
-- the unit still attacks. Unit table: docs/re/save.md, Battle screens. The player's body is held at full.
L.on_frame(function()
  for i = 0, 31 do
    local a = (BASE or 0x0228CFC0) + i * 0xFC
    local max = memory.readword(a + 2)
    -- a real unit's left arm has the id after its body's
    if max > 0 and max < 1000 and memory.readword(a + 10) == memory.readword(a + 4) + 1 then
      -- control: with --var BODY=1 their bodies are broken instead, which must win the mission after the next attack
      memory.writeword(a, (BODY and max ~= 33) and 0xFFFF or max)
      if max ~= 33 then
        memory.writeword(a + 6, 0xFFFF)
        memory.writeword(a + 12, 0xFFFF)
      end
    end
  end
end)
