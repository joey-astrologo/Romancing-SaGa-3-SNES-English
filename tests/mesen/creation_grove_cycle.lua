-- Julian wraps both lists, returns to stars, then chooses Martial Skill.
return function(root,hook,entry,read,word,fail,tick)
    local frame=0
    local function key()
        if frame<120 or frame%30>=4 then return nil end
        if frame<300 then return "start" end
        if frame<330 then return nil end
        if frame<334 then return "a" end
        if frame<540 then return nil end
        if frame<600 then return "a" end
        if frame<690 then return "start" end
        if frame<870 then return "down" end
        if frame<900 then return "a" end
        if frame<1170 then return "down" end
        if frame<1200 then return "b" end
        if frame<1230 then return "a" end
        if frame<1290 then return "up" end
        if frame<1320 then return "a" end
    end
    emu.addEventCallback(function()
        local name=key()
        if name then emu.setInput({[name]=true},0) end
    end,emu.eventType.inputPolled)
    local shots={[1190]="starsBack",[1220]="weaponsBack",[1250]="weaponsNone",
                 [1280]="weaponsFinal",[1315]="profile"}
    for i=0,6 do shots[680+30*i]="stars"..i end
    for i=0,9 do shots[890+30*i]="weapons"..i end
    emu.addEventCallback(function()
        frame=tick()
        local shot=shots[frame]
        if not shot then return end
        local file=assert(io.open(root..shot..".png","wb"))
        file:write(emu.takeScreenshot())
        file:close()
        entry(shot,string.format("%d %d %d %d",read(0x3D85),read(0x3D86),read(0xF308),read(0xF309)))
        if frame==1315 then entry("done",frame) emu.stop(0) end
    end,emu.eventType.endFrame)
end
