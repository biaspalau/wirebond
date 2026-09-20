#!/usr/bin/env bash

set -euo pipefail

LAB_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
GENERATED_DIR="${LAB_DIR}/generated"
#wirebond option for specific file analysis
option="${1:-}"

#add option argument for file to call if need only one specific file
SPECIFIC_FILE="${2:-}"


#for each folder in the generated directory
for folder in "${GENERATED_DIR}"/*; do
    if [ -d "$folder" ]; then
        echo "Found folder: $folder"
        for file in "$folder"/*; do
            #for file *.pcap
            if [[ "$file" == *.pcap ]]; then
                file="${file%.pcap}"
                if [ -f "$file".pcap ]; then
                    #if $option == compare, add two files for comparison where regex  file1: "$file".pcap==capture_A.*.[1] file2: "$file".pcap == capture_B.*.[1]
                    if [ "$option" == "compare" ]; then
                        file1="${file}.pcap"
                        echo "File1: $file.pcap"
                        # file2 == file1 replace "_A_" element with"_B_"
                        file2="${file/_A_/_B_}.pcap"
                        echo "File2: $file2"
                        echo "Comparing files: $file1 and $file2"
                        wirebond compare "$file1" "$file2" --ip 10.10.2.2
                        sleep 1
                        continue
                    fi
                    echo "Analyzing file: $file.pcap"
                    wirebond $option "$file".pcap --ip 10.10.2.2
                    sleep 1
                fi
            fi
            #if specific file is provided, break after analyzing it
            if [ -n "$SPECIFIC_FILE" ]; then
                break 2
            fi
        done
    fi
done
