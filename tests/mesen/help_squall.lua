-- Use ordinary attacks for the first four actors. Move left to Thomas's spell.
HELP_SQUALL=true
HELP_CAST=true
dofile((assert(os.getenv("RS_OPENING")):gsub("opening.lua","help_use.lua")))
