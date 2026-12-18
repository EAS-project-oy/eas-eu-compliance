#!/usr/bin/env python3

"""This is sample order and calculate request to EAS API for order with company VAT number validation
  For more help please visit help.easproject.com

Install: python -m pip install aiohttp python-jose
Run: python sample_calculate.py sample_order.json

"""

# python standard library
import argparse, asyncio, datetime, json, os, re, sys, xml.etree.ElementTree as ET
from urllib.parse import parse_qs, urlsplit

# python packages
import aiohttp, jose, jose.jwt

# configuration
PRODUCTION = False
REDIRECT_URI = 'https://shop.example/return'
CLIENT_ID = '<CLIENT_ID>'
CLIENT_SECRET = '<CLIENT_SECRET>'

# Endpoints
EAS_TEST_API = 'https://internal1.easproject.com/api'
EAS_PRODUCTION_API = 'https://confirmation1.easproject.com'
VIES_URL = 'https://ec.europa.eu/taxation_customs/vies/services/checkVatService'

async def main():
  # read order json from file
  parser = argparse.ArgumentParser()
  parser.add_argument('order', help='JSON file containing the calculate request body')
  args = parser.parse_args()

  with open(args.order) as f:
    order_json = json.load(f)

  vat = order_json['recipient_company_vat']
  country = order_json['delivery_country']

  # validate EU VAT
  if vat and country and not order_json['is_delivery_to_person']:
    # correct for Greece country code
    if country == 'GR':
      country = 'EL'

    # remove non alpha-digits
    vat = re.sub(r'[^A-Za-z0-9]', '', vat)
    
    # remove first two letters of country code
    if vat.startswith(country):
      vat = vat[2:]

    envelope = ET.Element('{http://schemas.xmlsoap.org/soap/envelope/}Envelope')
    body = ET.SubElement(envelope, '{http://schemas.xmlsoap.org/soap/envelope/}Body')
    check = ET.SubElement(body, '{urn:ec.europa.eu:taxud:vies:services:checkVat:types}checkVat')
    ET.SubElement(check, '{urn:ec.europa.eu:taxud:vies:services:checkVat:types}countryCode').text = country
    ET.SubElement(check, '{urn:ec.europa.eu:taxud:vies:services:checkVat:types}vatNumber').text = vat

    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(5)) as session:
      res = await session.request( 'POST', VIES_URL, data=ET.tostring(envelope), headers={
        'Content-Type': 'text/xml; charset=utf-8'
        , 'SOAPAction': ''
      })
      xml = await res.text()
    root = ET.fromstring(xml)
    valid = root.find('.//{urn:ec.europa.eu:taxud:vies:services:checkVat:types}checkVatResponse/{urn:ec.europa.eu:taxud:vies:services:checkVat:types}valid')
    
    if valid != 'true':
      print(xml)
      if valid is None:
        raise Exception('Missing validity result')
      if valid.text == 'false':
        raise Exception('VAT validation failed')

  # get OAUTH token
  API_URL = EAS_PRODUCTION_API if PRODUCTION else EAS_TEST_API
  async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(5)) as session:
    res = await session.request('POST', API_URL + '/auth/open-id/connect', data={
      'client_id': CLIENT_ID,
      'client_secret': CLIENT_SECRET,
      'grant_type': 'client_credentials',
    })
    j = await res.json()

  access_token =  j['access_token']
  print('access_token', access_token)
  
  # send /calculate request
  async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(5)) as session:
    res = await session.request( 'POST', API_URL + '/calculate', json=order_json, headers={
      'Authorization': 'Bearer ' + access_token,
      'x-redirect-uri': REDIRECT_URI,
    })

    confirmation_url =  await res.json()
  print('confirmation_url', confirmation_url)

  CONFIRM_URL = 'https://apieas.easproject.com' if PRODUCTION else 'https://confirmation1.easproject.com'

  # if /calculate response is a link to confirmation page and company VAT is present
  # then automate user confirmation popup dialog and return eascompliance_redirect_confirm link
  if confirmation_url.startswith(CONFIRM_URL):
    # obtain token from calc response
    token = parse_qs(urlsplit(confirmation_url).query).get('token')[0]
    print('token', token)

    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(5)) as session:
      res = await session.request('GET', CONFIRM_URL + '/api/fc/data/' + token)
      fcc_data = await res.json()

      print('fc_data', json.dumps(fcc_data, indent=2))

      fcc_id = fcc_data['id']
      print('fcc_id', fcc_id)

      res = await session.request( 'POST', CONFIRM_URL + '/api/confirmation', json={
        'fcc_recipient_company_vat': vat,
        'fc_representation_confirm': True,
        'fcc_special_note': 'N/A',
        'id': fcc_data['id'],
        'redirectURI': REDIRECT_URI,
        'timestamp_year': datetime.date.today().year,
        'fcc_recipient_company_vat_validated': True,
      })

      fcc_confirmation = await res.json()
      print('fcc_confirmation', json.dumps(fcc_confirmation, indent=2))
      payment_url = fcc_confirmation['paymentURL']
      print('payment_url', payment_url)

  else:
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(5)) as session:
      res = await session.request('GET', API_URL + '/auth/keys')
      keys = await res.json()
    key = keys['default']
    print('key', key)

    token = str(parse_qs(urlsplit(confirmation_url).query).get('eas_checkout_token')[0]).strip('"')
    print('token', token)

    payload = jose.jwt.decode(token, key, algorithms=['RS256'], options={'verify_aud': False})
    print('payload', json.dumps(payload, indent=2))



if __name__ == '__main__':
  sys.exit(asyncio.run(main()))
