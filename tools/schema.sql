CREATE TABLE inputs(path TEXT PRIMARY KEY, bytes INTEGER, sha256 TEXT);
CREATE TABLE assets(name TEXT PRIMARY KEY, unity_id INTEGER, offset INTEGER, content TEXT);
CREATE TABLE archive(key TEXT PRIMARY KEY, offset INTEGER, size INTEGER, purpose TEXT);
CREATE TABLE strings(category TEXT, id INTEGER, ja TEXT, en TEXT, PRIMARY KEY(category,id));
CREATE TABLE events(line INTEGER PRIMARY KEY, raw TEXT, label TEXT, tag TEXT, command TEXT, ja TEXT, en TEXT);
CREATE INDEX labels ON events(label);
CREATE TABLE glyphs(code TEXT PRIMARY KEY, glyph TEXT, evidence TEXT, votes TEXT);
CREATE TABLE slots(category TEXT, slot INTEGER, offset INTEGER UNIQUE, raw BLOB, decoded TEXT,
                   archive_ja TEXT, archive_en TEXT, unity_ja TEXT, unity_en TEXT, status TEXT,
                   PRIMARY KEY(category,slot));
CREATE TABLE pointers(event_id INTEGER PRIMARY KEY, offset INTEGER UNIQUE, start INTEGER, end INTEGER);
CREATE INDEX targets ON pointers(end);
CREATE TABLE messages(line INTEGER PRIMARY KEY, last_line INTEGER, label TEXT, context TEXT, kind TEXT,
                      ja TEXT, en TEXT, ja_cells TEXT, en_cells TEXT, status TEXT, repeats INTEGER,
                      hits INTEGER, flags TEXT);
CREATE INDEX statuses ON messages(status);
CREATE TABLE candidates(line INTEGER REFERENCES messages, offset INTEGER, size INTEGER,
                        PRIMARY KEY(line,offset));
CREATE INDEX locations ON candidates(offset);
CREATE VIEW event_matches AS
SELECT c.line, c.offset, c.size, p.event_id, p.start, p.end
FROM candidates c JOIN pointers p ON p.event_id = (
 SELECT event_id FROM pointers WHERE end > c.offset ORDER BY end,event_id LIMIT 1
) AND c.offset >= p.start AND c.offset + c.size <= p.end;
CREATE TABLE differences(reference TEXT, bank INTEGER, changed_bytes INTEGER, first_offset INTEGER,
                         last_offset INTEGER, PRIMARY KEY(reference,bank));
CREATE VIEW review AS
SELECT m.line, m.label, m.context, m.kind, m.status, m.flags, m.ja, m.en, m.repeats, m.hits,
 (SELECT group_concat(printf('%06X',offset), ' ') FROM candidates c WHERE c.line=m.line) AS offsets
FROM messages m;
CREATE TABLE descriptions(section TEXT, slot INTEGER, offset INTEGER, raw BLOB, decoded TEXT,
                          status TEXT, PRIMARY KEY(section,slot));
CREATE TABLE skill_help_map(skill INTEGER PRIMARY KEY, lookup_offset INTEGER UNIQUE NOT NULL,
    help_slot INTEGER, section TEXT NOT NULL DEFAULT 'help' CHECK(section='help'),
    FOREIGN KEY(section,help_slot) REFERENCES descriptions(section,slot));
CREATE VIEW skill_review AS
SELECT m.skill, m.lookup_offset, m.help_slot, n.offset AS name_offset, n.decoded AS name,
       d.offset AS help_offset, d.decoded AS description, d.status AS text_match,
       m.skill+1 AS remaster_id, n.archive_ja, n.archive_en, h.ja, h.en
FROM skill_help_map m JOIN slots n ON n.category='skills' AND n.slot=m.skill
LEFT JOIN descriptions d ON d.section=m.section AND d.slot=m.help_slot
LEFT JOIN strings h ON h.category='skill_help' AND h.id=m.skill+1;
CREATE TABLE description_matches(section TEXT, slot INTEGER, category TEXT, id INTEGER,
   PRIMARY KEY(section,slot,category,id), FOREIGN KEY(section,slot) REFERENCES descriptions,
   FOREIGN KEY(category,id) REFERENCES strings);
CREATE INDEX message_labels ON messages(label,line);
CREATE VIEW event_review AS
SELECT e.event_id, e.offset, e.size, m.line, m.label, m.kind, m.status, m.flags, m.ja, m.en,
       (SELECT count(*) FROM messages other JOIN event_matches nearby USING(line)
         WHERE nearby.event_id=e.event_id AND other.status IN ('seed','unique_candidate')
           AND other.label=m.label AND other.label!='' AND other.line!=m.line
           AND other.line BETWEEN m.line-100 AND m.line+100 AND
              ((other.line<m.line AND nearby.offset+nearby.size<=e.offset) OR
               (other.line>m.line AND e.offset+e.size<=nearby.offset))) AS neighbors
FROM event_matches e JOIN messages m USING(line);
CREATE TABLE route_dialogue(
    line INTEGER REFERENCES messages, hero TEXT, event_id INTEGER REFERENCES pointers,
    prefix_offset INTEGER NOT NULL, tail_offset INTEGER NOT NULL, ja TEXT, en TEXT,
    next_event INTEGER REFERENCES pointers, PRIMARY KEY(line,hero));
CREATE TABLE event_instructions(
    event_id INTEGER NOT NULL REFERENCES pointers, offset INTEGER PRIMARY KEY,
    size INTEGER NOT NULL CHECK(size>0), opcode TEXT NOT NULL, arguments TEXT NOT NULL,
    line INTEGER REFERENCES messages, CHECK((opcode='speech')=(line IS NOT NULL)));
