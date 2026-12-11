# Architecture Comparison: Monolithic vs Microservices

## 1. Introduction

Software architecture describes how an application is structured and how
its components communicate. This document compares monolithic and
microservices architectures using the Online Food Ordering System as an
example.

## 2. Monolithic Architecture

In a monolithic architecture, the main application modules are built and
deployed as one unit. The user interface, business logic, and
data-access logic are part of the same application.

For the Food Ordering System, the modules may include: - Registration,
login, and profile - Restaurant listing and search - Food menu -
Shopping cart - Order placement - Payment management - Order tracking -
Delivery management

A typical monolithic implementation uses one application and often one
shared database.

### Advantages

-   Simple to develop and run for a small project.
-   Easier local debugging.
-   Internal function calls are straightforward.
-   Fewer deployment and infrastructure components.
-   Suitable for prototypes and small applications.

### Disadvantages

-   The whole application is usually deployed together.
-   Scaling one busy feature may require scaling the entire application.
-   A failure in a shared application process may affect many features.
-   As the codebase grows, changes can become harder to isolate.
-   Teams may become tightly coupled when working on the same codebase.

## 3. Microservices Architecture

In microservices architecture, an application is divided into small
services organized around business capabilities. Each service can be
developed, deployed, and scaled independently. Services communicate
through APIs or asynchronous messages.

For the Food Ordering System, possible services are: 1. User Service 2.
Restaurant Service 3. Menu Service 4. Cart Service 5. Order Service 6.
Payment Service 7. Tracking Service 8. Delivery Service

Each service should own its data. A service should access another
service's information through that service's API or published events
rather than directly querying its database.

### Advantages

-   Services can be deployed independently.
-   Individual services can be scaled based on demand.
-   Failures can be isolated when resilience is designed correctly.
-   Teams can work on different services independently.
-   Each service can use technology suited to its needs, when justified.

### Disadvantages

-   More complex to develop, test, deploy, and monitor.
-   Network communication introduces latency and failure possibilities.
-   Data consistency across services requires careful design.
-   Authentication and authorization must work across service
    boundaries.
-   Requires operational tooling such as centralized logging and
    distributed tracing.

## 4. Comparison Table

  -----------------------------------------------------------------------
  Factor                  Monolithic Architecture Microservices
                                                  Architecture
  ----------------------- ----------------------- -----------------------
  Structure               One integrated          Multiple independent
                          application             services

  Deployment              Usually one deployment  Services deployed
                          unit                    independently

  Code organization       Modules in one          Separate service
                          application             codebases or deployable
                                                  units

  Database                Often one shared        Each service owns its
                          database                data

  Communication           Function or module      APIs and/or messages
                          calls                   

  Scaling                 Usually scale the whole Scale selected services
                          application             

  Fault isolation         Often more tightly      Can isolate failures
                          coupled                 with resilience
                                                  patterns

  Development complexity  Lower initially         Higher operational and
                                                  design complexity

  Testing                 Easier to test as one   Requires service and
                          application initially   integration testing

  Maintenance             Can become difficult as Clear boundaries help,
                          code grows              but distributed
                                                  complexity grows

  Technology choice       Usually a common stack  Different stacks are
                                                  possible

  Infrastructure          Relatively simple       More infrastructure and
                                                  monitoring required

  Best suited for         Small applications and  Larger systems with
                          prototypes              independently evolving
                                                  capabilities
  -----------------------------------------------------------------------

## 5. Food Ordering System: Architecture Mapping

  -----------------------------------------------------------------------
  Food ordering feature   Monolithic              Microservices
                          implementation          implementation
  ----------------------- ----------------------- -----------------------
  Registration and login  User module             User Service

  Restaurant listing      Restaurant module       Restaurant Service

  Food menu               Menu module             Menu Service

  Shopping cart           Cart module             Cart Service

  Order placement         Order module            Order Service

  Online payment          Payment module          Payment Service

  Order tracking          Tracking module         Tracking Service

  Delivery management     Delivery module         Delivery Service
  -----------------------------------------------------------------------

## 6. Architecture Diagrams

### Monolithic architecture

``` text
             Customer / Admin
                    |
                    v
          Food Ordering Application
          +-----------------------+
          | User and Login        |
          | Restaurant Listing    |
          | Food Menu             |
          | Shopping Cart         |
          | Order Placement       |
          | Payment Management    |
          | Order Tracking        |
          | Delivery Management   |
          +-----------------------+
                    |
                    v
              Shared Database
```

### Microservices architecture

``` text
              Customer / Admin
                     |
                     v
                 API Gateway
                     |
       +-------------+-------------+
       |             |             |
       v             v             v
   User Service  Restaurant     Menu Service
                    Service
       |             |             |
       v             v             v
    Users DB     Restaurant DB   Menu DB

       +-------------+-------------+
                     |
          +----------+----------+
          |          |          |
          v          v          v
      Cart Service Order      Payment
                    Service   Service
          |          |          |
          v          v          v
       Cart DB    Orders DB  Payments DB
                     |
                +----+----+
                |         |
                v         v
          Tracking     Delivery
           Service     Service
                |         |
                v         v
           Tracking   Delivery DB
             Data
```

The diagram is conceptual. In a production design, the Tracking Service
may consume order and delivery events and maintain its own read model
rather than directly accessing other services' databases.

## 7. Which Architecture Should Be Used?

### Choose monolithic architecture when:

-   The application is small.
-   The team is small.
-   Development time is limited.
-   The system has straightforward requirements.
-   Simple deployment is more important than independent scaling.

### Choose microservices architecture when:

-   Different business capabilities need independent releases.
-   Individual services have significantly different scaling needs.
-   Multiple teams own different capabilities.
-   The organization can support distributed systems operations.
-   Service boundaries and data ownership are well understood.

Microservices are not automatically better. They introduce network,
deployment, security, and data-consistency complexity. A modular
monolith can be a sensible first step, with services extracted later
when there is a clear need.

## 8. Important Clarification for This Project

The single-file Flask monolithic version is a monolithic application.

The single-file Flask microservices-style version is an educational
simulation: it separates service responsibilities and uses separate
SQLite database files, but all routes still execute in one Flask
process. It does not provide independent service deployment or true
network-based inter-service communication.

A genuine microservices implementation would run each service
separately, expose service APIs, use service-owned databases, and
coordinate workflows through APIs or events. An API Gateway would route
client requests to those services.

## 9. Conclusion

Monolithic architecture offers simplicity and is suitable for small
applications and prototypes. Microservices architecture offers
independent deployment and scaling, but requires stronger operational
practices and careful handling of distributed data and communication.

For the Online Food Ordering System, both designs can implement the same
eight features. The key difference is how the application is divided,
deployed, scaled, and maintained.
