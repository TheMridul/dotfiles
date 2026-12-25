#!/bin/bash
# First boot of a spot-box. The time limit comes first, so it holds even if the
# rest fails; the instance is created with "shutdown means terminate".
shutdown -P +@MINUTES@ "spot-box time limit"
cat > /usr/local/bin/idle-stop <<'X'
#!/bin/bash
S=/run/idle-since; now=$(date +%s)
if [ "$(awk '{print ($2>0.4)}' /proc/loadavg)" = 1 ]; then rm -f $S; exit; fi
[ -f $S ] || echo $now > $S
[ $((now-$(cat $S))) -gt $((@IDLE@*60)) ] && { shutdown -c; shutdown -P now idle; }
X
chmod 755 /usr/local/bin/idle-stop
echo '*/5 * * * * root /usr/local/bin/idle-stop' > /etc/cron.d/idle-stop
install -d -o ubuntu -g ubuntu /work
# Many agents connect at once; the default allows 10 sessions per connection.
printf 'MaxSessions 100\nMaxStartups 100:30:200\n' > /etc/ssh/sshd_config.d/10-spot-box.conf
systemctl reload ssh || true
export DEBIAN_FRONTEND=noninteractive
A=$(uname -m); [ $A = aarch64 ] && { GA=arm64 NA=arm64; } || { GA=amd64 NA=x64; }
apt-get update -q && apt-get install -y -q gcc g++ libc6-dev make git rsync jq zstd unzip time podman uidmap slirp4netns fuse-overlayfs postgresql-client @PACKAGES@
[ -z "@GO@" ] || curl -fsSL "https://go.dev/dl/go@GO@.linux-$GA.tar.gz" | tar -xz -C /usr/local
if [ -n "@NODE@" ]; then
  V=$(curl -fsSL https://nodejs.org/dist/index.json | jq -r 'map(select(.version|startswith("v@NODE@.")))[0].version')
  curl -fsSL "https://nodejs.org/dist/$V/node-$V-linux-$NA.tar.xz" | tar -xJ -C /usr/local --strip-components=1
fi
loginctl enable-linger ubuntu
[ -z "@POSTGRES@" ] || sudo -iu ubuntu podman pull -q docker.io/library/postgres:@POSTGRES@-alpine
touch /work/ready
