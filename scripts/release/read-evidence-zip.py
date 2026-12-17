"""Read the one expected JSON member without extracting a GitHub artifact."""
import io
import json
import sys
import zipfile

LIMIT = 64 * 1024


def main():
    blob = sys.stdin.buffer.read(LIMIT + 1)
    if len(blob) > LIMIT:
        raise ValueError("zip size")
    with zipfile.ZipFile(io.BytesIO(blob)) as archive:
        member, = archive.infolist()
        if member.filename != "ecs-evidence.json" or not 0 < member.file_size < LIMIT:
            raise ValueError("unexpected artifact member")
        print(json.dumps(json.loads(archive.read(member))))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, zipfile.BadZipFile):
        sys.exit("Invalid evidence artifact")
