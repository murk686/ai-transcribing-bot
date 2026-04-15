def merge_speaker_transcript(segments, speakers):

    transcript = []

    for seg in segments:

        seg_start = seg.get("start", 0)
        seg_end = seg.get("end", 0)

        best_speaker = "Unknown"
        max_overlap = 0

        for sp in speakers:

            sp_start = sp.get("start", 0)
            sp_end = sp.get("end", 0)

            # 🔥 calculate overlap duration
            overlap = max(0, min(seg_end, sp_end) - max(seg_start, sp_start))

            # pick speaker with MAX overlap
            if overlap > max_overlap:
                max_overlap = overlap
                best_speaker = sp.get("speaker", "Unknown")

        text = seg.get("text", "").strip()

        if not text:
            continue

        line = f"{best_speaker}: {text}"
        transcript.append(line)

    return "\n".join(transcript)