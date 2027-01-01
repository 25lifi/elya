# a few pictures of each scene: bash test.sh "case 1 45,70" "fog 1 60" …   (two at a time) → media/t-NAME
P=/home/user/clip-studio/.venv3d/bin/python; cd "$(dirname "$0")"; run() { rm -f media/t-$1$2/f*.png; $P open3.py --film $1 --cut $2 --out media/t-$1$2 --width ${W:-480} --samples ${S:-8} --list $3 --threads 2 --prev --pre FAST > media/t-$1$2.log 2>&1 || tail -3 media/t-$1$2.log; }
export -f run; export P W S; printf '%s\n' "$@" | xargs -P 2 -I{} bash -c 'run {}'
