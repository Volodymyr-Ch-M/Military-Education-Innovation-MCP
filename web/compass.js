// Decorative contour lines and compass, scaled for high-density screens.
const canvas=document.getElementById('map');
new ResizeObserver(()=>{
  const w=canvas.clientWidth,h=canvas.clientHeight,d=devicePixelRatio;
  canvas.width=w*d;canvas.height=h*d;
  const c=canvas.getContext('2d');
  c.scale(d,d);
  const fade=c.createLinearGradient(w*.38,0,w,0);
  fade.addColorStop(0,'#8ec9ce00');fade.addColorStop(1,'#8ec9ce55');
  c.strokeStyle=fade;
  for(let k=-30;k<40;k++){
    c.beginPath();
    for(let x=w*.38;x<w+4;x+=3){
      const y=k*10+30*Math.sin(x/55+k*.15)+20*Math.cos(x/89-k*.08)+9*Math.sin(x/21);
      c.lineTo(x,y);
    }
    c.stroke();
  }
  c.translate(w*.859,h/2);c.rotate(.27);
  c.strokeStyle='#e8cf9caa';c.fillStyle='#eed19d';
  for(const r of [48,54,76,105]){
    c.beginPath();c.arc(0,0,r,0,Math.PI*2);c.stroke();
  }
  for(let i=0;i<72;i++){
    c.beginPath();c.moveTo(0,54);c.lineTo(0,i%3?57:62);c.stroke();c.rotate(Math.PI/36);
  }
  for(let i=0;i<8;i++){
    const r=i%2?39:69;
    for(const side of [-1,1]){
      c.beginPath();c.moveTo(0,-r);c.lineTo(side*8,-8);c.lineTo(0,0);c.closePath();
      c.fillStyle=side===1?'#eed19d':'#1e4558';c.fill();c.stroke();
    }
    c.rotate(Math.PI/4);
  }
  c.beginPath();c.arc(0,0,5,0,Math.PI*2);c.fillStyle='#17374f';c.fill();c.stroke();
}).observe(canvas);
