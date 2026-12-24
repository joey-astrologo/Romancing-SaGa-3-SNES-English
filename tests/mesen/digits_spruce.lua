-- Preserve Brook's controller schedules. Follow the last two packets
-- from the original age and suffix setup through the final name upload.
return function(root,hook,entry,read,word,fail,tick)
    local log=assert(io.open(root.."ages.tsv","w"))
    local function record(pc)
        local endPos=0x3fde+word(0x610)
        local q={}
        for i=endPos-18,endPos-1 do q[#q+1]=string.format("%02X",read(i)) end
        log:write(string.format("%06X %d %d %d %s\n",pc,emu.getState().masterClock,
            read(0x647),read(0x668),table.concat(q)))
        log:flush()
    end
    hook(0xc59c8e,record)
    hook(0xc59cd9,record)
    local route=tonumber(os.getenv("RS_CREATION"))
    local function sample()
        local frame=tick()
        if frame==296 or frame==325 or frame==(route<4 and 488 or 490) or route==8 and frame==840 then
            local bytes={}
            local function region(a,b)
                for i=a,b-1 do bytes[#bytes+1]=string.char(emu.read(i,emu.memType.snesVideoRam)) end
            end
            region(0x4020,0x42a0) -- native digits
            region(0x6580,0x7580) -- four uploaded roster rows
            region(0x8800,0x9000) -- left tilemap
            local file=assert(io.open(root..frame..".vram","wb"))
            file:write(table.concat(bytes))
            file:close()
        end
        return frame
    end
    dofile(os.getenv("RS_BROOK"))(root,hook,entry,read,word,fail,sample)
end
