![1](1.png)


# challange
```
## Background

Years after walking away from the scene, a retired hacker has left pieces of his identity scattered across the open internet.

At first glance, it looks like nothing more than a leaked conversation screenshot. But buried in that image is the first thread of a much larger trail. Public profiles, forgotten details, and small mistakes begin to connect into something more deliberate.

Someone wanted this person found.
## Your Assignment

You are an OSINT investigator tasked with identifying the retired hacker and tracing the clues he left behind.

Start with the conversation screenshot, follow his online presence, connect the exposed details, and use the final evidence to determine where the trail ends.
```
![2](2.png)
```
This task includes an example of active OSINT. In the real world, interacting with discovered infrastructure or accounts can be risky, may alert the target, and should only be done with proper authorisation. For this room, the interaction and response are part of the controlled challenge setup.
```

# start solution
Start with collectinf info all i can get from, challange and image.
```
WKM1337? 2:45 AM
yo man, you still alive?? haven't heard from you since the forum got taken down lool

JJ ^_^ 2:46 AM
yeee still here, been trying to lay low for awhile. honestly i'm kind of done with all that scene 👀

WKM1337? 2:46 AM
wait seriously?? what happened to you homie

JJ ^_^ 2:47 AM
idk man, got into hiking and cycling. started going outside more after all those years staring at screens doing sketchy stuff, feels way better...

WKM1337? 2:48 AM
ngl that's actually kind of fire! how does one track all that stuff 🤔

JJ ^_^ 2:48 AM
i use komoot, it's sick for logging routes and plannew new ones. here's my profile if you wanna see my trails or follow me

https://www.komoot.com/user/5667624959835

WKM1337? 2:49 AM
bro you really traded hacking for hiking 💀 respect honestly, will check this out eventually.

JJ ^_^ 2:50 AM
hahaha yeah. fresh air hits different after years in a basement. try it sometime, you won't regret it.
```


User: JJ ^_^
contacted : WKM1337
userprofile : https://www.komoot.com/user/5667624959835
extra info : jimleepro1-cell/jimleepro1-cell
mail: jimleepro1@gmail.com


### komoot
![3](3.png)

full name : Jim Lee
Then found github.
![4](4.png)

and then found old username of this user.
![5](5.png)

Nothing else was found so decide to go with archive.org as not much was found with both username.
And found more files.
![6](6.png)

But nothing there. 
So then down to basic.
So i donwload repo for check extra things.
![7](7.png)

and with that got our mail address.
And found something with https://epieos.com
![8](8.png)

As per instruction details we can easily contact with target with no problem.
And searching using usernames for info.
![9](9.png)

got a thread link for this user of his last run.
![10](10.png)

And got a destination image :
![12](12.jpg)

city : Timișoara
tram station: Piața Gheorghe Domășneanu

```
Here's a concise OSINT report describing the reasoning process.

### OSINT Geolocation Report

**Objective:** Identify the tram station shown near the location in the image.

#### 1. Initial Visual Analysis

The image contains several useful clues:

* A clearly visible business sign: **IRIGATII.RO**
* European-style road markings and traffic lights
* A wide divided boulevard with overhead utility lines

The **IRIGATII.RO** sign is the strongest clue because it is a unique business name.

#### 2. Business Identification

Searching for **IRIGATII.RO** leads to the business located at:

* irigatii.ro
* **Calea Buziașului 13, Timișoara, Romania**

The company's contact page states:

> "...la capătul liniei Tramvaiului 4..." ("at the end of Tram Line 4"). ([irigatii.ro][1])

This confirms that the image was taken close to the end of Tram Line 4.

#### 3. Nearby Transit Search

Using the business location as the reference point, nearby transit stops were examined.

The closest tram-related stops include:

* **AEM (Dräxlmaier)**
* Piața Gheorghe Domășneanu
* Mecatim
* Fabrica de Detergenți ([Timisoreni.ro][2])

#### 4. Matching the Challenge Hint

The challenge hint stated:

* **3 words**
* **First word has exactly 5 letters**

Comparing nearby stop names:

| Station                       | Words | First word length |
| ----------------------------- | ----: | ----------------: |
| AEM                           |     1 |                 3 |
| Mecatim                       |     1 |                 8 |
| Fabrica de Detergenți         |     3 |                 8 |
| **Piața Gheorghe Domășneanu** | **3** |           **5** ✅ |

The only nearby tram station satisfying both constraints is:

> **Piața Gheorghe Domășneanu**

### Conclusion

The geolocation process was:

1. Extract the visible business name (**IRIGATII.RO**).
2. Locate the business in **Timișoara**.
3. Search for nearby tram stations.
4. Apply the challenge hint (3 words, first word = 5 letters).
5. Identify **Piața Gheorghe Domășneanu** as the best match. ([irigatii.ro][1])
```


For contact number, just send hii to gmail and got a automated reply. Which has his number.
number : +40743321239