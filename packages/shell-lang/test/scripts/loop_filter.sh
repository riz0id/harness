cat f | grep a > g

for X in *.t; do
  if [ "$X" = skip.t ]; then
    continue;
  fi

  cat "$X" >> h
done
