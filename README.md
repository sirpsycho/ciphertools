# Ciphertools

A CLI tool for cryptanalysis and decoding, containing various tools for analyzing and decoding data.

## Installation

Clone/download this repo, and then run these commands to install:

```bash
cd ciphertools
pip install -e .
```

This makes the `ciphertools` command available system-wide.

## Usage

### General

```bash
ciphertools <category> <tool> [options]
ciphertools -h                    # Show all categories
ciphertools <category> -h         # Show tools in category
ciphertools <category> <tool> -h  # Show tool-specific help
```

### Morse Code Tools

Show available morse tools:

```bash
ciphertools morse -h
```

#### Tool: `encode`

Encode text to morse code.

```bash
ciphertools morse encode "Hello world."
# Output: .... . .-.. .-.. --- / .-- --- .-. .-.. -.. .-.-.-

# Use single quotes to avoid shell expansion of special characters
ciphertools morse encode 'Price: $100!'
```

#### Tool: `decode`

Decode morse code to text (expects spaces between letters, `/` for word boundaries).

```bash
ciphertools morse decode ".... . .-.. .-.. --- / .-- --- .-. .-.. -.. .-.-.-"
# Output: HELLO WORLD.

ciphertools morse decode "... --- ..."
# Output: SOS
```

#### Tool: `decode_no_spaces`

This tool takes in a series of dits (`.`) and dahs (`-`) without spacing indicators, and generates and ranks possible translations
```bash
# General usage
ciphertools morse decode_no_spaces -i "...---..."

# Try reversed input too (`--.-.` -> `.-.--`)
ciphertools morse decode_no_spaces -i "...---..." -r

# Try swapped dots/dashes (ie, `...---...` -> `---...---`)
ciphertools morse decode_no_spaces -i "...---..." -s

# Skip ranking (faster, just get all possibilities)
ciphertools morse decode_no_spaces -i "...---..." --no-rank

# Show more results in the terminal output summary
ciphertools morse decode_no_spaces -i "...---..." --num-results 50

# Custom output directory
ciphertools morse decode_no_spaces -i "...---..." -o my_output
```

### Video Analysis Tools

Show available video tools:

```bash
ciphertools video -h
```

#### Tool: `analyze_brightness`

Analyze average frame brightness in video files and generate visualization graphs.

```bash
# General
ciphertools video analyze_brightness -i "video.mov"

# Don't show plot windows, just save files
ciphertools video analyze_brightness -i "video.mp4" --no-display

# Custom output directory
ciphertools video analyze_brightness -i "video.mov" -o my_output
```
