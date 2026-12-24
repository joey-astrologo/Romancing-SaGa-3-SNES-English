-- Observe the active first-row panel without changing game state or input.
return function(root,hook,read,word,tick)
    local log=assert(io.open(root.."panels.tsv","w"))
    local function event(addr)
        if tick()<10470 or tick()>10680 then return end
        local ptr=read(0x9ac)*65536+word(0x9aa)
        local row=read(0x92a)
        local width=addr==0xc2384f and emu.getState()["cpu.a"]%256 or read(0x980)
        log:write(string.format("%d %06X %06X %d %d\n",tick(),addr,ptr,row,width))
        log:flush()
        if addr~=0xc2384f and row==0 then
            local f=assert(io.open(root..string.format("%06x-%06x.bin",ptr,addr),"wb"))
            local buf={}
            for j=0x8a00,0x8dff do buf[#buf+1]=string.char(read(j)) end
            f:write(table.concat(buf))
            f:close()
        end
    end
    for _,a in ipairs({0xc2384f,0xc2380f,0xc23813}) do hook(a,event) end
    -- Khamsin lasts about six frames. Sample the center to allow for
    -- readback lag at both the panel opening and the switch to targeting.
    local shots={[10503]="khamsin",[10580]="longsword",[10680]="hand_axe",
                 [10700]="tomahawk",[10750]="fairy",[11650]="damage"}
    emu.addEventCallback(function()
        local name=shots[tick()]
        if name then
            local f=assert(io.open(root..name..".png","wb"))
            f:write(emu.takeScreenshot())
            f:close()
        end
    end,emu.eventType.endFrame)
end
