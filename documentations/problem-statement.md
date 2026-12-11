# Problem Statement: Online Food Ordering System

## 1. Project Title

**Online Food Ordering System using Microservices Architecture**

## 2. Introduction

The Online Food Ordering System is a web-based application that allows
customers to register, log in, browse restaurants, view food menus, add
items to a cart, place orders, make or select a payment method, and
track deliveries. An administrator can assign delivery partners and
update delivery progress.

The project is designed around microservice boundaries so that major
business capabilities are separated into services. For an academic
demonstration, the services may be represented in a single source-code
file while retaining separate service responsibilities and data stores.

## 3. Problem

Traditional manual food ordering can involve phone calls, handwritten
orders, delayed communication, and limited visibility into order
progress. Customers may find it difficult to compare restaurants, review
menus, manage orders, and know whether an order has been received,
prepared, picked up, or delivered. Restaurant and delivery staff also
need a convenient way to view and update order information.

The proposed system provides a centralized digital interface for
customers and administrators while organizing backend responsibilities
into distinct services.

## 4. Objectives

-   Provide customer registration, login, and profile management.
-   Allow customers to browse and search restaurants.
-   Display food items with descriptions and prices.
-   Support adding, removing, and changing cart quantities.
-   Accept delivery addresses and create unique order IDs.
-   Record payment method and transaction status.
-   Display order progress: Received, Preparing, Picked Up, and
    Delivered.
-   Allow an administrator to assign a delivery partner and update
    delivery status.
-   Demonstrate service boundaries and data separation associated with
    microservices architecture.

## 5. Scope

### Customer functions

1.  Register and log in.
2.  View and update profile details and delivery address.
3.  Search and browse restaurants.
4.  View restaurant menus.
5.  Add food items to the cart and update quantities.
6.  Place an order with a delivery address.
7.  Select a payment method.
8.  View order history and track an order.

### Administrator functions

1.  View placed orders.
2.  Assign a delivery partner.
3.  Update delivery status.
4.  Review the current order progress.

### Out of scope for the academic prototype

-   Live restaurant inventory and kitchen integrations.
-   Real-time GPS tracking.
-   Production-grade payment processing.
-   SMS, email, and push notifications.
-   Refunds, cancellations, coupons, and ratings.
-   Multi-restaurant checkout and advanced dispatch optimization.

## 6. Proposed Services

  -----------------------------------------------------------------------
  Service                 Main responsibility     Example data
  ----------------------- ----------------------- -----------------------
  User Service            Registration,           Users, credentials,
                          authentication, profile addresses

  Restaurant Service      Restaurant listing and  Restaurant details
                          search                  

  Menu Service            Food catalogue and      Food items,
                          prices                  descriptions, prices

  Cart Service            Shopping cart           Item IDs and quantities
                          operations              

  Order Service           Checkout and order      Order ID, customer,
                          creation                address, total, items

  Payment Service         Payment method and      Method, transaction
                          status                  reference, status

  Tracking Service        Order progress          Current order status

  Delivery Service        Partner assignment and  Partner and delivery
                          delivery updates        status
  -----------------------------------------------------------------------

## 7. Functional Requirements

-   **FR-01:** The system shall allow a new customer to register using a
    name, email, and password.
-   **FR-02:** The system shall authenticate registered customers.
-   **FR-03:** The customer shall be able to view and update profile
    information.
-   **FR-04:** The system shall list restaurants and support searching
    by restaurant name or cuisine.
-   **FR-05:** The system shall display menu items, descriptions, and
    prices.
-   **FR-06:** The customer shall be able to add items to the cart.
-   **FR-07:** The customer shall be able to update item quantities or
    remove items.
-   **FR-08:** The system shall calculate the cart total.
-   **FR-09:** The customer shall be able to submit a delivery address
    and place an order.
-   **FR-10:** The system shall generate a unique order ID.
-   **FR-11:** The customer shall be able to select a payment method and
    view its recorded status.
-   **FR-12:** The customer shall be able to view order history and
    order status.
-   **FR-13:** An administrator shall be able to assign a delivery
    partner.
-   **FR-14:** An administrator shall be able to update delivery status.
-   **FR-15:** The system shall show the latest available delivery and
    tracking information.

## 8. Non-Functional Requirements

-   **Usability:** The interface should be simple and responsive.
-   **Maintainability:** Business responsibilities should be separated
    into clearly defined services.
-   **Security:** Passwords must be stored using a suitable
    password-hashing algorithm; authenticated and administrative routes
    must be protected.
-   **Reliability:** Invalid requests and missing records should be
    handled gracefully.
-   **Data integrity:** Orders, payments, and delivery records should be
    associated using stable identifiers.
-   **Scalability:** In a fully deployed microservices implementation,
    individual services should be independently deployable and scalable.

## 9. Assumptions and Constraints

-   The academic prototype uses sample restaurants and menu items.
-   A local SQLite database may be used for demonstration.
-   Payment processing is simulated unless a genuine payment provider is
    integrated.
-   A single-file implementation is a teaching/demo arrangement; it does
    not by itself provide independently deployable microservices.
-   A production deployment would require separate service processes,
    API authentication, secure secrets, logging, monitoring, backups,
    and robust inter-service communication.

## 10. Expected Outcome

The expected outcome is a working food ordering prototype that
demonstrates the complete customer ordering journey and basic
administrator delivery management. The design also illustrates how the
system's business capabilities can be divided into microservices for
independent development and deployment.

## 11. Conclusion

The proposed Online Food Ordering System reduces the complexity of
manual ordering by providing a digital platform for restaurant
discovery, ordering, payment-status recording, and delivery tracking.
Separating the system into service boundaries provides a foundation for
a more scalable and maintainable architecture.
