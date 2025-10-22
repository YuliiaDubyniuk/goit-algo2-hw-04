## Logistics Network: Maximum Flow Simulation

## Overview

This task models a logistics network of 2 Hubs, 4 Warehouses, and 14 Stores.  
The goal is to determine the maximum possible flow of goods using the Edmonds-Karp algorithm.

## Data

Logistics network is represented as a Weighted Directed Graph.

|    Type    | Node IDs |            Meaning            |
| :--------: | :------: | :---------------------------: |
|    Hubs    |   0, 1   |     Main goods terminals      |
| Warehouses |   2-5    |    Logistics middle points    |
|   Stores   |   6-19   |  Delivery destination points  |
|    S, T    |  20, 21  | Super-source and Super-sink\* |

\* The Edmonds-Karp algorithm requires a single source and a single sink. Our logistics system has 2 supply points (hubs) and 14 demand points (stores). Therefor, we add to our model single supply point (super-source) and unified destination point (super-sink) to find out maximum flow in our logistics system.

Each directed edge (u -> v) represents a transportation route with its capacity limit.

**Edges (with capacities)**:

From Hubs to Warehouses  
(0 -> 2, 25), (0 -> 3, 20), (0 -> 4, 15)  
(1 -> 4, 15), (1 -> 5, 30), (1 -> 3, 10)

From Warehouses to Stores  
(2 -> 6, 15), (2 -> 7, 10), (2 -> 8, 20)  
(3 -> 9, 15), (3 -> 10, 10), (3 -> 11, 25)  
(4 -> 12, 20), (4 -> 13, 15), (4 -> 14, 10)  
(5 -> 15, 20), (5 -> 16, 10), (5 -> 17, 15)  
(5 -> 18, 5), (5 -> 19, 10)

## Methodology

We leverage the Edmonds-Karp algorithm to solve this task. It repeatedly finds augmenting paths using BFS and increases the flow along the smallest available capacity on that path, also called bottleneck.

## Results

**Maximum Flow = 115 units**

The final flow value 115 represents the maximum total throughput of goods that the network can deliver simultaneously from all hubs to all stores.  
The Edmonds-Karp algorithm guarantees finding the maximum flow. When the algorithm finished, there was no longer any complementary path from super-source to super-sink in the residual graph, which means that there is no path where a positive flow can still be added. This also means that it is impossible to increase the total flow either by redirecting or by increasing the flow along existing paths without changing the capacity of the edges. This, consequently, is the indicator for optimality that was achieved.

## Analysis

- Flow distribution per hub and per store is provided in `terminal_store_deliveries.csv`. That file has calculated data that shows the volume of goods that were actually delivered from hubs and stores.
- Hub 1 delivered 60 units. Hub 2 delivered 55 units. So Hub 1 is the slightly larger contributor to the final delivered volume.
- The smallest single capacity in your network is Warehouse 4 -> Store 13 (edge 5 -> 18) with capacity = 5. There are also several other relatively small capacities (10). Small-capacity links become local bottlenecks and they limit how much that particular store can receive.
- Stores 3, 9, 12, 13, 14 do not have any deliveries. This happens because their upstream warehouses did not receive enough inbound flow from hubs and total incoming flow to a warehouse was smaller than the sum of its outgoing capacities. Due to that and based on the order in which augmenting paths in Edmonds-Karp algorithms are found, those particular stores are not supplied.  
  We can increase supply to Stores 3, 9, 12, 13, and 14 by increasing capacities on specific routes:
  - For Store3 -> increase upstream inbound capacity Hub1 -> Warehouse1 (0->2), as currently Warehouse 1 received 25 units total from Hub1 and used them to serve Store1(15) and Store2(10) and Store3 got 0 despite 2->8 having capacity 20
  - For Store 9 -> also increase one of the upstream capacities Hub1 -> Warehouse3 (0->4) or Hub2 -> Warehouse3 (1->4).
  - For Stores 12, 13, 14 -> increase Hub2 -> Warehouse4 (1->5) and/or increase the direct warehouse->store edges 5->17, 5->18, 5->19 as needed.
- There are multiple bottlenecks in the logistics network that can be removed:
  - Most of Hubs -> Warehouses edges are fully saturated in the final flow. Increasing capacity on one or more of these will often yield the largest increase in total throughput as they feed multiple downstream stores.
  - Increasing capacity in a local bottleneck Warehouse4 -> Store13, will help that store directly (in case when provided upstream supply is available).
  - Adding alternative routes also will create additional warehouse -> store or hub -> warehouse links to give the residual graph more routing options

## Real-World Interpretation of Nodes and Edges

|       Type        | Graph element |                                Meaning                                 |
| :---------------: | :-----------: | :--------------------------------------------------------------------: |
|   Hubs(sources)   |  Nodes 0 & 1  |                   Main supplier or logistics center                    |
|    Warehouses     |   Nodes 2-5   |                Regional storage and distribution points                |
|   Stores(sinks)   |  Nodes 6-19   |                          End-customer outlets                          |
|   Edge capacity   | Edges' weight |            Max goods that can pass per time unit (e.g. day)            |
| Super-source/sink | Nodes 20 & 21 | Virtual points just for convenience modeling of multiple sources/sinks |
