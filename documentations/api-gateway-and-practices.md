# API Gateway and Microservices Practices

## 1. Purpose

An API Gateway is the single entry point through which a client accesses
backend microservices. It receives client requests, routes them to the
appropriate service, and returns the response. It can also provide
shared capabilities such as authentication, request validation, rate
limiting, logging, and API versioning.

For the academic Food Ordering System prototype, Flask routes act as the
application entry points. The single-file demonstration is not a
production API Gateway and does not run each service as a separate
process. The design below describes how the system should be organized
when evolved into independently deployable microservices.

## 2. Proposed High-Level Flow

``` text
Customer Web / Mobile App
          |
          v
      API Gateway
          |
   +------+------+---------+---------+---------+
   |      |      |         |         |         |
   v      v      v         v         v         v
 User  Restaurant Menu    Cart      Order   Payment
Service Service  Service Service   Service  Service
                                      |
                                      v
                              Tracking Service
                                      |
                                      v
                               Delivery Service
```

Each service owns its business logic and its data. Services communicate
through documented APIs or asynchronous events.

## 3. Suggested API Endpoints

The following is a proposed API contract. Endpoint names may be adapted
to the implementation.

### User Service

  Method   Endpoint                Purpose
  -------- ----------------------- ------------------------------
  POST     `/api/users/register`   Register a customer
  POST     `/api/users/login`      Authenticate a customer
  GET      `/api/users/me`         Retrieve the current profile
  PUT      `/api/users/me`         Update the profile

### Restaurant Service

  Method   Endpoint                            Purpose
  -------- ----------------------------------- ----------------------------
  GET      `/api/restaurants`                  List or search restaurants
  GET      `/api/restaurants/{restaurantId}`   Get restaurant details

### Menu Service

  ----------------------------------------------------------------------------------------
  Method                  Endpoint                                 Purpose
  ----------------------- ---------------------------------------- -----------------------
  GET                     `/api/restaurants/{restaurantId}/menu`   List a restaurant's
                                                                   menu

  GET                     `/api/menu/items/{itemId}`               Get a food item
  ----------------------------------------------------------------------------------------

### Cart Service

  Method   Endpoint                     Purpose
  -------- ---------------------------- -----------------------
  GET      `/api/cart`                  View the current cart
  POST     `/api/cart/items`            Add an item
  PATCH    `/api/cart/items/{itemId}`   Change quantity
  DELETE   `/api/cart/items/{itemId}`   Remove an item

### Order Service

  Method   Endpoint                  Purpose
  -------- ------------------------- ----------------------------
  POST     `/api/orders`             Place an order
  GET      `/api/orders`             List the customer's orders
  GET      `/api/orders/{orderId}`   Retrieve order details

### Payment Service

  -----------------------------------------------------------------------------
  Method                  Endpoint                      Purpose
  ----------------------- ----------------------------- -----------------------
  POST                    `/api/payments`               Start a payment

  GET                     `/api/payments/{paymentId}`   Retrieve payment status

  POST                    `/api/payments/webhook`       Receive a verified
                                                        provider callback
  -----------------------------------------------------------------------------

### Tracking Service

  Method   Endpoint                           Purpose
  -------- ---------------------------------- -------------------------
  GET      `/api/orders/{orderId}/tracking`   Retrieve order progress

### Delivery Service

  --------------------------------------------------------------------------------
  Method                  Endpoint                         Purpose
  ----------------------- -------------------------------- -----------------------
  POST                    `/api/deliveries`                Create or assign a
                                                           delivery

  PATCH                   `/api/deliveries/{deliveryId}`   Update partner or
                                                           delivery status
  --------------------------------------------------------------------------------

## 4. Example Request and Response

### Place an order

Request:

``` http
POST /api/orders
Content-Type: application/json
Authorization: Bearer <access-token>
```

``` json
{
  "deliveryAddress": "Customer delivery address",
  "items": [
    {
      "foodItemId": 101,
      "quantity": 2
    }
  ],
  "paymentMethod": "UPI"
}
```

Example response:

``` json
{
  "orderId": "FOOD8A12BC34",
  "status": "Received",
  "total": 360.00,
  "message": "Order created"
}
```

The server must calculate prices from trusted menu data. It must not
trust a total amount submitted by the client.

## 5. Recommended Order Flow

1.  The customer signs in through the User Service.
2.  The customer searches restaurants and retrieves menus.
3.  The Cart Service stores the selected item IDs and quantities.
4.  The Order Service validates the cart and creates an order.
5.  The Payment Service processes or records the selected payment
    method.
6.  The Tracking Service exposes the current order state.
7.  The Delivery Service assigns a delivery partner and updates delivery
    progress.
8.  Tracking information is updated when the order or delivery state
    changes.

## 6. API Gateway Responsibilities

-   Route requests to the correct service.
-   Validate access tokens and enforce authorization.
-   Validate request formats and required fields.
-   Apply rate limits to reduce abuse.
-   Add request IDs for tracing requests across services.
-   Record access logs without logging passwords, tokens, or payment
    secrets.
-   Handle service timeouts and return consistent error responses.
-   Publish and maintain API documentation.
-   Support versioning, for example `/api/v1/orders`.

The gateway should not contain all business logic. Business rules should
remain in the service that owns the relevant capability.

## 7. Microservices Design Practices

### Service ownership

Each service should own a clearly defined business capability and its
data. Avoid allowing one service to directly read or modify another
service's database.

### Independent deployment

Run each service as its own process or deployable unit. Give each
service its own configuration, health endpoint, logs, and release
lifecycle.

### Inter-service communication

Use synchronous HTTP APIs for request/response operations. Use a message
broker and events for workflows that can happen asynchronously, such as
`OrderCreated`, `PaymentSucceeded`, `DeliveryAssigned`, and
`OrderDelivered`.

### Data consistency

A distributed workflow may span multiple databases. Use an approach such
as the Saga pattern to coordinate steps and define compensating actions
when a later step fails. Avoid assuming that a single database
transaction can cover all services.

### Resilience

Set connection and request timeouts. Use bounded retries with backoff
only for safe or idempotent operations. Consider circuit breakers and
graceful failure handling.

### Idempotency

Use idempotency keys for operations such as order creation and payment
initiation so that retries do not create duplicate orders or charges.

### Security

-   Use HTTPS between clients, gateways, and services.
-   Hash passwords with Argon2id or bcrypt using a maintained library.
-   Store secrets outside source code.
-   Apply role-based authorization to administrator operations.
-   Validate all input on the server.
-   Verify payment-provider webhook signatures.
-   Never store raw card details or UPI PINs.

### Observability

Use structured logs, correlation IDs, metrics, and distributed tracing.
Each service should expose health and readiness checks.

### API documentation

Document endpoints, request schemas, response schemas, authentication
requirements, status codes, and error formats using OpenAPI.

## 8. Suggested Standard Error Response

``` json
{
  "error": {
    "code": "RESOURCE_NOT_FOUND",
    "message": "The requested order was not found",
    "requestId": "req-example-123"
  }
}
```

Use appropriate HTTP status codes, such as: - `200 OK` -- successful
retrieval or update. - `201 Created` -- resource created. -
`400 Bad Request` -- invalid request. - `401 Unauthorized` -- missing or
invalid authentication. - `403 Forbidden` -- authenticated but not
permitted. - `404 Not Found` -- resource does not exist. -
`409 Conflict` -- conflicting state or duplicate request. -
`429 Too Many Requests` -- rate limit exceeded. -
`500 Internal Server Error` -- unexpected server failure. -
`503 Service Unavailable` -- service temporarily unavailable.

## 9. Important Note About the Single-File Demonstration

A single Python file with separate functions and SQLite files is useful
for a classroom demonstration of service boundaries. It is not
equivalent to a fully distributed microservices system. To make it
genuinely microservices-based: 1. Move each service into its own
application/process. 2. Give each service its own API and database. 3.
Route client requests through a gateway or reverse proxy. 4. Secure
service-to-service communication. 5. Add monitoring, retries, health
checks, and deployment configuration.

## 10. Conclusion

A well-designed API Gateway simplifies client access while keeping
business responsibilities inside their respective services. Clear
service ownership, secure APIs, resilient communication, data
consistency, and observability are essential practices for a reliable
microservices system.
