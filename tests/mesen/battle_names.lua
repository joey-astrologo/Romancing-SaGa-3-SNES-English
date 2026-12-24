-- Extend the existing command-list observer with the separate actor header.
return function(root,hook,read,word,tick)
    dofile(assert(os.getenv("RS_COMMANDS")))(root,hook,read,word,tick)
    local saved=false
    if os.getenv("RS_NAME_CHECKPOINT") then
        hook(0x00FF07,function()
            if saved or tick()~=10400 then return end
            saved=true
            local out=assert(io.open(root.."battle.mss","wb"))
            out:write(emu.createSavestate())
            out:close()
        end)
    end
    local log=assert(io.open(root.."headers.tsv","w"))
    local count=0
    local function record(addr)
        if tick()<10470 or tick()>12362 then return end
        if addr==0xC237A9 then count=count+1 end
        local source=read(0x9AC)*65536+word(0x9AA)
        local cells=addr==0xC237A9 and emu.getState()["cpu.a"]%256 or read(0x980)
        log:write(string.format("%d %06X %06X %d\n",tick(),addr,source,cells))
        log:flush()
        if addr==0xC237A9 then return end
        local file=assert(io.open(root..string.format("%02d-%06x.bin",count,addr),"wb"))
        local data={}
        for pos=0x8400,0x87ff do data[#data+1]=string.char(read(pos)) end
        file:write(table.concat(data))
        file:close()
    end
    for _,addr in ipairs({0xC237A9,0xC237CB,0xC237CF}) do hook(addr,record) end
end
