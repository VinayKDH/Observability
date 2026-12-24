# Detection Rules

The only MVP detection rule is repeated failure:

- same tenant, agent and nonempty root error category;
- at least three distinct failed completed roots;
- preceding rolling 24-hour window;
- evidence evaluated on the recommendations request.

Threshold crossings between evaluations are not inferred.
