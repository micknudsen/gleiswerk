# Keep railway logic independent of the local browser interface

Closing or refreshing a browser tab should leave live tracking undisturbed.
The local application owns the railway state and validates operator actions
while the browser displays that state and submits requests. This adds a
communication step but lets us test the railway rules in simulation and
change the interface without rewriting those rules.
