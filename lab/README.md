## hosts

wb-client
wb-router
wb-server

## networks

10.10.1.0/24
10.10.2.0/24

## topology

wb-client
10.10.1.2
   |
10.10.1.1
wb-router
10.10.2.1
   |
10.10.2.2
wb-server

## virtual links

wb-client
    eth0
      |
      |
   r-client
wb-router
   r-server
      |
      |
    eth0
wb-server

##namespaces topology


wb-client                    wb-router                     wb-server
-----------                  -----------                   ----------
eth0 10.0.1.2/24 <-------> eth0 10.0.1.1/24
                               |
                               |
                          eth1 10.0.2.1/24 <-------> eth0 10.0.2.2/24

Default GW: 10.0.1.1                          Default GW: 10.0.2.1