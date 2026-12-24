return function(dest,variant,hook,read,word,entry,record)
    local function write(pos,value)
        emu.write(pos,value,emu.memType.snesWorkRam)
    end
    local function flag(index,x)
        local pos = 0xF46A+index//2
        local old = read(pos)
        write(pos,index%2==0 and x*16+old%16 or old-old%16+x)
    end
    local function dump(pos,n)
        local bytes = {}
        for i=0,n-1 do bytes[i+1]=string.format("%02X",read(pos+i)) end
        return table.concat(bytes)
    end
    if dest==0x412 then
        flag(0xA7,0)
        for i=0x30,0x36 do flag(i,0) end
        flag(0x35,12)
    elseif dest==0x8CF then
        flag(0xAC,0) flag(0xA9,6) flag(0xD5,0) flag(0xB0,0)
    end
    local pending
    local function snapshot(kind)
        entry(kind,table.concat({dump(0xF319,1),dump(0xF047,8),dump(0xF32A,64),dump(0xF36A,256)}," "))
    end
    hook(0xC029E4,function()
        if variant=="protected" then
            -- Protected equipment stays on. Bag items use a separate loop.
            write(0xF047,0x70) write(0xF04D,0x71) write(0xF04E,0x14)
            write(0xF32A,0x70) write(0xF32B,3)
            write(0xF32C,0x14) write(0xF32D,2)
            write(0xF36A+0x14,98)
        end
        record("observe")
        snapshot("seize")
        pending = "items"
    end)
    hook(0xC039C5,function()
        if variant=="carry" then
            write(0xF31C,0xFF) write(0xF31D,0xFF)
        end
        record("observe")
        entry("sum",dump(0xF31C,4).." "..dump(0xEF01,4))
        pending = "total"
    end)
    hook(0xC031A6,function()
        if variant=="custom" or variant=="empty" then
            write(0xEF00,read(0xF000))
            local name = {0x87,0x91,0xA9,0x96,0x20,0xE0,0x54,0x55}
            for i=1,8 do write(0xF2FF+i,name[i]) end
            if variant=="empty" then write(0xF300,0x50) end
        end
        record("observe")
        entry("name",dump(0xEF00,1).." "..dump(0xF000,1).." "..dump(0xF300,8))
        pending = "buffer"
    end)
    hook(0xC01BC6,function()
        if pending=="items" then snapshot("stored")
        elseif pending=="total" then entry("total",dump(0xF31C,4))
        elseif pending=="buffer" then entry("buffer",dump(0xD56D,8)) end
        pending = nil
    end)
end
