-- Read the command row before and after staging, without editing input or RAM.
return function(root,hook,read,word,tick)
    local log=assert(io.open(root.."staging.tsv","w"))
    local n=0
    local function event(pc)
        local frame=tick()
        if frame<10470 or frame>12360 then return end
        local ptr=read(0x9AC)*65536+word(0x9AA)
        local row=read(0x92A)
        local cells=pc==0xC2384F and emu.getState()["cpu.a"]%256 or read(0x980)
        log:write(string.format("%d %06X %06X %d %d\n",frame,pc,ptr,row,cells))
        if pc==0xC2384F then return end
        if pc==0xC2380B then n=n+1 end
        local file=assert(io.open(root..string.format("%02d-%06x.bin",n,pc),"wb"))
        local offset=0x8A00+1024*row
        local buf={}
        for j=offset,offset+1023 do buf[#buf+1]=string.char(read(j)) end
        file:write(table.concat(buf))
        file:close()
    end
    for _,pc in ipairs({0xC2384F,0xC2380B,0xC23817}) do hook(pc,event) end
    local shots={[10503]="khamsin",[10580]="longsword",[10680]="hand_axe",
                 [10700]="tomahawk",[10730]="wolf",[10750]="fairy",
                 [10805]="sarah",[10895]="thomas",[11485]="call",
                 [11570]="throw",[11650]="damage",[12360]="remaining"}
    emu.addEventCallback(function()
        local name=shots[tick()]
        if name then
            local f=assert(io.open(root..name..".png","wb"))
            f:write(emu.takeScreenshot())
            f:close()
        end
        if tick()==12361 then log:close() end
    end,emu.eventType.endFrame)
end
