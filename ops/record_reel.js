// Records the reel playing in the current Instagram tab and saves it to ~/Downloads, for pipeline/watch.py.
// Run it with the Claude in Chrome javascript tool on an open reel page (https://www.instagram.com/reel/<code>/).
// Set window.__reelName first; it records in real time (the reel's length), so check window.__rec until state is "done".
// Nov 24: it stops when the video ends or loops back (a setTimeout stop stalled and never fired), and unmutes first
// (Instagram starts reels muted, which records silence). If Chrome leaves the download as a <uuid>.tmp in ~/Downloads
// instead of overthought_reel_<code>.webm, that .tmp is the recording: copy it out and give watch.py the copy.
(() => {
  const NAME = window.__reelName || 'reel';
  const vids = [...document.querySelectorAll('video')];
  const v = vids.find(x => !x.paused) || vids[0];
  v.loop = false;
  v.muted = false; v.volume = 1;
  v.pause(); v.currentTime = 0;
  const chunks = [];
  const rec = new MediaRecorder(v.captureStream(), {mimeType: 'video/webm;codecs=vp8,opus'});
  rec.ondataavailable = e => e.data.size && chunks.push(e.data);
  window.__rec = {state: 'recording', size: 0, seconds: v.duration, t: 0};
  let last = 0;
  const stop = () => { if (rec.state !== 'inactive') rec.stop(); };
  v.addEventListener('timeupdate', () => {
    window.__rec.t = v.currentTime;
    if (v.currentTime < last - 1 || v.currentTime >= v.duration - 0.05) stop();
    last = v.currentTime;
  });
  v.addEventListener('ended', stop);
  rec.onstop = () => {
    const blob = new Blob(chunks, {type: 'video/webm'});
    window.__rec.size = blob.size;
    window.__rec.state = 'done';
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = 'overthought_reel_' + NAME + '.webm';
    document.body.appendChild(a); a.click(); a.remove();
  };
  rec.start(500);
  v.play();
  return window.__rec;
})()
