# Docker Images Repository

## Description

This repo is for referencing in docker build locally to create an image for network troubleshooting. </br>
</br>


## Image Contents


</br>

Base OS | Version | 
------- | ------- |
Ubuntu  | Latest  |

</br>

Installed Packages: </br>
 - [tcping](https://neoctobers.readthedocs.io/en/latest/linux/tcpping_on_ubuntu.html)
 - [MTR](https://en.wikipedia.org/wiki/MTR_(software))
 - [ping](https://packages.ubuntu.com/search?keywords=inetutils-ping)
 - [dnsutils](https://packages.ubuntu.com/jammy/i386/bind9-dnsutils/filelist)
 - [netcat/ncc](https://packages.ubuntu.com/jammy/netcat)
 - [nmap](https://packages.ubuntu.com/jammy/nmap)
 - [curl](https://packages.ubuntu.com/jammy/curl)
</br>

## How to Use this Project
### Run Once
</br>

This is a repo to use as a URL source for generating a docker image with relevant tools running on ubuntu latest image.  
Copy and paste below into your local terminal to build the image in docker: </br>

    docker pull ghcr.io/dpsiom/docker-mgmt-img:latest
<!-- docker build github.com/greyinghair/docker-img-network-testing -t "network-testing-img" -->

</br>

Verify image is now available in docker: </br>

    docker image ls

</br>

Create container based off the image and connect interactively to it: </br>

    sudo docker run --name <container_name> -it ghcr.io/dpsiom/docker-mgmt-img:latest

</br>

### Run Everytime 
</br> 

If Container still running just attach to it: </br>

	docker attach <container_name>

If it isn’t running then start and attach: </br>
	
    docker start -a -i <container_name>

</br>

## Release versions

Automated GitHub releases use UTC calendar dates, such as `v2027.01.02`;
additional releases on the same day use `v2027.01.02.2`, etc. Existing tags
and releases remain unchanged. Container tags use the UTC workflow-run date
and run number (e.g. `2027.01.02.42`) and retain a compatible compact alias
(`20270102-42`), plus `latest` and the source `sha-…` tag. Retries reuse
their version rather than allocating a new tag.
