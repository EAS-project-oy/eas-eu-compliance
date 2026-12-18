# Calculate API sample

This is a demonstration checkout integration. `sample_calculate.py` reads an order, checks a company's VAT number with the EU VIES service, obtains an OAuth access token, and submits the order to the EAS calculate API. It then either submits a confirmation or decodes a checkout token, depending on the URL returned by the API. 

## Prerequisites and setup

- Python 3 and network access to the configured EAS and VIES endpoints.
- EAS client credentials for the environment being used and store URL.
- Install the third-party dependencies:

```sh
python -m pip install aiohttp python-jose
```

- The script uses corresponding `CLIENT_ID` or `CLIENT_SECRET` constants, which initially contain a placeholder.
- Review `PRODUCTION`, the endpoint constants, and `REDIRECT_URI` near the top of the script. `REDIRECT_URI` is an example URL and should be replaced with the appropriate return URL for your online store.

From the script folder, run:

```sh
python sample_calculate.py sample_order.json
```

The positional argument is the path to the JSON order file. The script prints intermediate responses and tokens to standard output; treat that output as sensitive.


## Input: `sample_order.json`

The file is the JSON body sent to `/calculate`. It contains order and delivery information, recipient details, and an order items. The supplied example is a company delivery to Greece. Values in the sample are illustrative. Change `is_delivery_to_person` to test delivery to private person.


