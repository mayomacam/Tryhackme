![1](1.png)
![2](2.png)

It's a web challange.
# port 3000 - webapp
We need to check and do all things for port 3000 webapp.
![3](3.png)

Let's register a account using `test:123456`.
![4](4.png)

There is only one js page `dashboard.js`.
![5](5.png)

For starter first claim rewards.
![6](6.png)
![7](7.png)

Next, checking vault
![8](8.png)

We can it is disabled, so let's enabled it.
![9](9.png)

After enabled clicking on `open vault` and got error saying i need `whale` tier to unlock it.
And current stats are
![10](10.png)


let's first try to manipulate values to see what happens.
![11](11.png)
![12](12.png)

but it didnt worked.
![13](!3.png)
![14](14.png)

Also try changing time left but it didnt worked.

after many test, last tested parallel and wasn't able to do anything, but all request showed same value.
![14](14.png)

so for parallel request, for abuse of api, create a new account `test1:123456` and try with 10 request at the same time.
![15](15.png)

and got successfully value to 550.
And become whale tier.
![16](16.png)

And was able to open vault and got flag.
