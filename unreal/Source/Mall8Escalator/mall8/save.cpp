#include "mall8/save.h"

#include <algorithm>

namespace mall8 {
namespace {

constexpr std::uint32_t kMagic = 0x5653384Du;  // "M8SV"
constexpr std::uint32_t kLegacySaveSchema = 1;
constexpr std::size_t kMaxBag = 1024;
constexpr std::size_t kHeaderSize = 4 + 4 + 8 + 4;

std::uint32_t Crc32(const std::uint8_t* data, std::size_t size) {
    std::uint32_t crc = 0xFFFFFFFFu;
    for (std::size_t i = 0; i < size; ++i) {
        crc ^= data[i];
        for (int bit = 0; bit < 8; ++bit) {
            crc = (crc >> 1) ^ (0xEDB88320u & (0u - (crc & 1u)));
        }
    }
    return ~crc;
}

void Put(std::vector<std::uint8_t>& out, std::uint64_t value, int bytes) {
    for (int i = 0; i < bytes; ++i) {
        out.push_back(static_cast<std::uint8_t>(value >> (8 * i)));
    }
}

void PutText(std::vector<std::uint8_t>& out, const std::string& text) {
    Put(out, text.size(), 1);
    out.insert(out.end(), text.begin(), text.end());
}

struct Reader {
    const std::uint8_t* data;
    std::size_t size;
    std::size_t pos = 0;
    bool ok = true;

    std::uint64_t Get(int bytes) {
        if (!ok || size - pos < static_cast<std::size_t>(bytes)) {
            ok = false;
            return 0;
        }
        std::uint64_t value = 0;
        for (int i = 0; i < bytes; ++i) {
            value |= static_cast<std::uint64_t>(data[pos++]) << (8 * i);
        }
        return value;
    }

    std::string Text() {
        const std::size_t length = static_cast<std::size_t>(Get(1));
        if (!ok || length > kMaxSavedIdBytes || size - pos < length) {
            ok = false;
            return std::string();
        }
        std::string text(reinterpret_cast<const char*>(data + pos), length);
        pos += length;
        return text;
    }
};

bool ValidState(const RunState& s) {
    const auto validFloor = [](int floor) { return floor >= kStreetFloor && floor <= kTopFloor; };
    const auto validId = [](const std::string& id) { return id.size() <= kMaxSavedIdBytes; };
    return static_cast<unsigned>(s.phase) <= static_cast<unsigned>(Phase::Completed) &&
           static_cast<unsigned>(s.last.route) <= static_cast<unsigned>(Route::Return) &&
           validFloor(s.visit.level) && validFloor(s.last.level) && validFloor(s.last.destination) &&
           s.draw.runLength <= kMaxRun && s.draw.bag.size() <= kMaxBag && s.draw.bagPos <= s.draw.bag.size() &&
           validId(s.visit.drawn) && validId(s.last.presented) &&
           std::all_of(s.draw.bag.begin(), s.draw.bag.end(), validId);
}

void PutState(std::vector<std::uint8_t>& out, const RunState& s) {
    Put(out, s.seed, 8);
    Put(out, static_cast<std::uint8_t>(s.phase), 1);
    Put(out, s.visit.id, 8);
    Put(out, static_cast<std::uint64_t>(s.visit.level), 1);
    PutText(out, s.visit.drawn);
    Put(out, s.visit.presentationFallback ? 1u : 0u, 1);
    Put(out, s.visit.forced ? 1u : 0u, 1);
    Put(out, s.last.visitId, 8);
    Put(out, static_cast<std::uint64_t>(s.last.level), 1);
    PutText(out, s.last.presented);
    Put(out, static_cast<std::uint8_t>(s.last.route), 1);
    Put(out, s.last.correct ? 1u : 0u, 1);
    Put(out, static_cast<std::uint64_t>(s.last.destination), 1);
    Put(out, s.draw.rng, 8);
    Put(out, s.draw.lastAnomalous, 1);
    Put(out, s.draw.runLength, 1);
    Put(out, s.draw.bagPos, 4);
    Put(out, s.draw.bag.size(), 2);
    for (const std::string& id : s.draw.bag) {
        PutText(out, id);
    }
}

bool GetState(Reader& in, RunState& s, std::uint32_t schema) {
    s.seed = in.Get(8);
    s.phase = static_cast<Phase>(in.Get(1));
    s.visit.id = in.Get(8);
    s.visit.level = static_cast<int>(in.Get(1));
    s.visit.drawn = in.Text();
    s.visit.presentationFallback = in.Get(1) != 0;
    const auto forced = schema == kLegacySaveSchema ? 0u : in.Get(1);
    s.visit.forced = forced == 1;
    s.last.visitId = in.Get(8);
    s.last.level = static_cast<int>(in.Get(1));
    s.last.presented = in.Text();
    s.last.route = static_cast<Route>(in.Get(1));
    s.last.correct = in.Get(1) != 0;
    s.last.destination = static_cast<int>(in.Get(1));
    s.draw.rng = in.Get(8);
    s.draw.lastAnomalous = static_cast<std::uint8_t>(in.Get(1));
    s.draw.runLength = static_cast<std::uint8_t>(in.Get(1));
    s.draw.bagPos = static_cast<std::uint32_t>(in.Get(4));
    const std::size_t count = static_cast<std::size_t>(in.Get(2));
    if (!in.ok || count > kMaxBag) {
        return false;
    }
    s.draw.bag.clear();
    for (std::size_t i = 0; i < count && in.ok; ++i) {
        s.draw.bag.push_back(in.Text());
    }
    return in.ok && in.pos == in.size && forced <= 1 && ValidState(s);
}

enum class SlotKind { Absent, Bad, Newer, Good };

struct Slot {
    SlotKind kind = SlotKind::Absent;
    std::uint64_t sequence = 0;
    RunState state;
};

Slot ReadSlot(ISlotStorage& storage, int index) {
    Slot slot;
    std::vector<std::uint8_t> bytes;
    if (!storage.Read(index, bytes)) {
        return slot;
    }
    slot.kind = SlotKind::Bad;
    if (bytes.size() < kHeaderSize + 4) {
        return slot;
    }
    Reader tail{bytes.data() + bytes.size() - 4, 4};
    if (static_cast<std::uint32_t>(tail.Get(4)) != Crc32(bytes.data(), bytes.size() - 4)) {
        return slot;
    }
    Reader head{bytes.data(), kHeaderSize};
    if (head.Get(4) != kMagic) {
        return slot;
    }
    const auto schema = static_cast<std::uint32_t>(head.Get(4));
    slot.sequence = head.Get(8);
    const std::size_t payload = static_cast<std::size_t>(head.Get(4));
    if (schema > kSaveSchema) {
        slot.kind = SlotKind::Newer;
        return slot;
    }
    if ((schema != kLegacySaveSchema && schema != kSaveSchema) || payload != bytes.size() - kHeaderSize - 4) {
        return slot;
    }
    Reader body{bytes.data() + kHeaderSize, payload};
    if (GetState(body, slot.state, schema)) {
        slot.kind = SlotKind::Good;
    }
    return slot;
}

int Latest(const Slot (&slots)[kSlotCount]) {
    int best = -1;
    for (int i = 0; i < kSlotCount; ++i) {
        if (slots[i].kind == SlotKind::Good && (best < 0 || slots[i].sequence > slots[best].sequence)) {
            best = i;
        }
    }
    return best;
}

}  // namespace

std::vector<std::uint8_t> EncodeRecord(const RunState& state, std::uint64_t sequence) {
    if (!ValidState(state)) {
        return {};
    }
    std::vector<std::uint8_t> payload;
    PutState(payload, state);
    std::vector<std::uint8_t> record;
    Put(record, kMagic, 4);
    Put(record, kSaveSchema, 4);
    Put(record, sequence, 8);
    Put(record, payload.size(), 4);
    record.insert(record.end(), payload.begin(), payload.end());
    Put(record, Crc32(record.data(), record.size()), 4);
    return record;
}

LoadStatus RunStore::Load(RunState& out) {
    const Slot slots[kSlotCount] = {ReadSlot(storage_, 0), ReadSlot(storage_, 1)};
    if (slots[0].kind == SlotKind::Newer || slots[1].kind == SlotKind::Newer) {
        return LoadStatus::NewerSchema;
    }
    const int best = Latest(slots);
    if (best >= 0) {
        out = slots[best].state;
        return LoadStatus::Loaded;
    }
    const bool nothing = slots[0].kind == SlotKind::Absent && slots[1].kind == SlotKind::Absent;
    return nothing ? LoadStatus::Empty : LoadStatus::Corrupt;
}

bool RunStore::Save(const RunState& state) {
    const Slot slots[kSlotCount] = {ReadSlot(storage_, 0), ReadSlot(storage_, 1)};
    if (slots[0].kind == SlotKind::Newer || slots[1].kind == SlotKind::Newer) {
        return false;  // never overwrite a save made by a later build
    }
    const int best = Latest(slots);
    const int target = best >= 0 ? 1 - best : 0;
    const std::uint64_t sequence = best >= 0 ? slots[best].sequence + 1 : 1;
    const std::vector<std::uint8_t> record = EncodeRecord(state, sequence);
    std::vector<std::uint8_t> written;
    return !record.empty() && storage_.Write(target, record) && storage_.Read(target, written) && written == record;
}

}  // namespace mall8
