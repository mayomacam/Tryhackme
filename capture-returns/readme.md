# Capture returns
![1](1.png)

# Solutions
## Task1
![2](2.png)
That download zip container files for list of users and passwords, to use.

## Task2
![3](3.png)

Let's first inspect it's html code.
Nothing in html code.

Test with `test:12`
![4](4.png)

It's `gunicorn 20.0.4` server.
Tried brute force, but each 2-3 request need to solve 3 captcha.
![5](5.png)

But with this captcha i noticed that `captcha=517` is being send in next page. what ever we send same value will be reflected in input field.
![6](6.png)

And only when captcha verification only then captcha link page can be accessed, and must answer 3 times captcha correct otherwise can't login.
![7](7.png)

so decide to command injection using `commix`,


