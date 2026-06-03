i=1
for f in $(ls -t *.jpg); do
  mv "$f" "Marker_${i}.jpg"
  ((i++))
done
