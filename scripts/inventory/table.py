import sys
C=['schema.org 30.1','gist 14.1.0','CCO 2.2 (with BFO)','W3C + EU Core stack (1)','SUMO + MILO','DBpedia ontology','Wikidata properties (2)']
Y,P,N='yes','partly','no'
R=[
('customer',(Y,'`customer`'),(N,'only in examples; `hasParty` is generic'),(N,'"purchaser" appears only inside a definition'),(N,''),(Y,'`customer`'),(N,''),(N,'')),
('supplier',(P,'`seller`, `provider`'),(N,''),(P,'`Contractor Role`'),(N,''),(P,'`Selling`, `manufacturer`'),(N,''),(N,'only `P5995` kit supplier (sport)')),
('person',(Y,'`Person`'),(Y,'`Person`'),(Y,'`Person`'),(Y,'`person:Person`'),(Y,'`Human`'),(Y,'`Person`'),(Y,'an item, not a property')),
('organisation',(Y,'`Organization`'),(Y,'`Organization`'),(Y,'`Commercial Organization`'),(Y,'`org:FormalOrganization`, `legal:LegalEntity`'),(Y,'`Organization`'),(Y,'`Organisation`, `Company`'),(Y,'an item; `P1454` legal form')),
('address',(Y,'`PostalAddress`'),(Y,'`PhysicalAddress`, `ElectronicAddress`'),(P,'`Email Address`; no postal address found'),(Y,'`locn:Address`'),(P,'`PostalPlace`, `workAddress`'),(Y,'`address`'),(Y,'`P6375` street address')),
('contract',(N,'nearest: `WarrantyPromise`, `Permit`'),(Y,'`Contract`, `Agreement`'),(P,'`Act of Contract Formation` (the act, not the contract)'),(P,'`odrl:Agreement` (usage rights)'),(Y,'`Contract`, `PurchaseContract`'),(N,'`contractor` is for buildings'),(N,'')),
('contract term / obligation',(N,'only `paymentDueDate`, `WarrantyPromise`'),(Y,'`ContractTerm`, `Commitment`, `ContingentObligation`'),(P,'`Process Requirement`, `Process Prohibition`, `Action Permission`'),(P,'`odrl:Duty`, `odrl:Prohibition`'),(Y,'`confersObligation`, `holdsObligation`'),(N,''),(N,'')),
('product',(Y,'`Product`'),(Y,'`ProductSpecification`, `CatalogItem`'),(P,'`Material Artifact`'),(N,''),(Y,'`Product`'),(P,'`product` (property)'),(Y,'`P1056` product produced')),
('order',(Y,'`Order`, `OrderItem`'),(P,'build from `Commitment` + `Offer`'),(N,''),(N,''),(Y,'`PurchaseOrder`'),(N,'`order` is a biology term'),(N,'')),
('invoice',(Y,'`Invoice`'),(N,''),(N,''),(N,'`AccountingDocument` is annual accounts'),(Y,'`Invoice`'),(N,''),(N,'')),
('payment',(Y,'`PayAction`, `PaymentMethod`'),(P,'`Transaction`'),(P,'`Act of Purchasing`, `Act of Repayment`'),(N,''),(P,'`Payment` (in the GPL finance file)'),(N,''),(N,'')),
('price',(Y,'`price`, `PriceSpecification`'),(P,'`Magnitude` + `UnitOfMeasure`'),(P,'`Financial Value`'),(N,''),(Y,'`price`'),(Y,'`price`'),(Y,'`P2284` price')),
('price change over time',(Y,'`validFrom`, `validThrough`, `priceValidUntil`'),(P,'`startDateTime`, `endDateTime` on a self-made price record'),(P,'BFO time regions; heavy'),(P,'`dct:valid`, OWL-Time; no price to attach to'),(P,'`holdsDuring`'),(N,''),(Y,'`P580`/`P582`/`P585` as qualifiers')),
('employee',(Y,'`employee`, `EmployeeRole`'),(P,'`Assignment`, `TemporalRelation`'),(Y,'`Act of Employment`, `Organization Member Role`'),(P,'`org:Membership`, `org:Post`, `org:reportsTo`'),(Y,'`employs`'),(P,'`employer`, `numberOfEmployees`'),(Y,'`P108` employer')),
('location',(Y,'`Place`'),(Y,'`GeoLocation`, `hasPhysicalLocation`'),(Y,'`Facility`, `Geospatial Region`'),(Y,'`dct:Location`'),(Y,'`GeographicArea`, `located`'),(Y,'`Place`'),(Y,'`P159` headquarters location')),
('event / complaint',(P,'`Event`; complaint only as `Review`'),(P,'`Event`; no complaint'),(P,'`Planned Act`; no complaint'),(P,'`prov:Activity`, `org:ChangeEvent`; no complaint'),(P,'`Process`; no complaint class found'),(P,'`Event`; no complaint'),(P,'`P793` significant event')),
('document',(Y,'`DigitalDocument`'),(Y,'`FormattedContent`, `Content`'),(Y,'`Document Content Entity`'),(Y,'`foaf:Document`'),(Y,'`Text`'),(Y,'`Document`'),(P,'as a source, `P248`')),
('provenance of a fact',(P,'`isBasedOn`, `sdPublisher` (documents only)'),(P,'`isBasedOn`, `isRecordedAt`'),(P,'`is about`, `Descriptive Information Content Entity`'),(Y,'`prov:wasDerivedFrom`, `prov:wasAttributedTo`'),(P,'`containsInformation`'),(N,''),(Y,'`P248` stated in, `P854` reference URL')),
('duplicate / same-as',(P,'`sameAs` (link to a reference page), `identifier`'),(P,'`isIdentifiedBy`, `ID`'),(P,'`designates`'),(P,'`skos:exactMatch`, `prov:alternateOf`'),(N,'none found by name'),(N,''),(Y,'`P2888` exact match, `P460` said to be the same as')),
]
print('| Business thing | '+' | '.join(C)+' |'); print('|'+'---|'*(len(C)+1))
for r in R: print('| '+r[0]+' | '+' | '.join('**'+a+'**'+(' '+b if b else '') for a,b in r[1:])+' |')
print('| **Total yes / partly / no** | '+' | '.join('%d / %d / %d'%tuple(sum(1 for r in R if r[i+1][0]==k) for k in (Y,P,N)) for i in range(len(C)))+' |')
