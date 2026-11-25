### /api/operation/  （88 个）

```
/api/operation/brokerageCollect/exportCollect
/api/operation/brokerageCollect/list
/api/operation/brokerageCollect/update
/api/operation/capital/addCapitalData
/api/operation/capital/countCollectAmount
/api/operation/capital/countPaymentAmount
/api/operation/capital/countReturnConfirm
/api/operation/capital/countTransferableAmount
/api/operation/capital/exportCapitalList
/api/operation/capital/getCapitalByBatchNoAndCompanyId
/api/operation/capital/queryAllStatusEnumOfCapital
/api/operation/capital/queryCapitalList
/api/operation/capital/updateStatusOfCapital
/api/operation/common/queryContractStatusEnum
/api/operation/common/queryInsuranceFromEnum
/api/operation/companyAndUser/bindingData
/api/operation/companyAndUser/queryBindCompaniesByUserId
/api/operation/companyAndUser/unbindingData
/api/operation/companyInfo/deleteByCompanyId
/api/operation/companyInfo/getCompanyAddress
/api/operation/companyInfo/getCompanyBasicInfo
/api/operation/companyInfo/getCompanyServiceRate
/api/operation/companyInfo/getCompanySettlementBank
/api/operation/companyInfo/getCompanyTaxInvoice
/api/operation/companyInfo/getLoanMerIdByCompanyId
/api/operation/companyInfo/getTaxTicketCompanyInfo
/api/operation/companyInfo/queryAllCompanies
/api/operation/companyInfo/queryAllCompaniesOfFullName
/api/operation/companyInfo/queryCompanyBasicInfoList
/api/operation/companyInfo/queryCompanyTypes
/api/operation/companyInfo/queryLikeCompanyNames
/api/operation/companyInfo/queryLoanCompanyList
/api/operation/companyInfo/queryOwnCompany
/api/operation/companyInfo/queryOwnerTypes
/api/operation/companyInfo/queryTaxpayerTypes
/api/operation/companyInfo/saveCompanyAddressData
/api/operation/companyInfo/saveCompanyBasicData
/api/operation/companyInfo/saveCompanyRateData
/api/operation/companyInfo/saveSettlementBankData
/api/operation/companyInfo/saveTaxInvoice
/api/operation/companyInfo/updateCompanyAddressByCondition
/api/operation/companyInfo/updateSettlementByCondition
/api/operation/contract/checkDuplicate
/api/operation/contract/exportContractList
/api/operation/contract/getDetailsByIdOrContractNo
/api/operation/contract/getFileStream
/api/operation/contract/getServiceRateByCompanies
/api/operation/contract/insertContractAndSigners
/api/operation/contract/queryContractCollectionAndInvoicingTypeEnum
/api/operation/contract/queryContractDataList
/api/operation/contract/queryContractList
/api/operation/contract/queryContractPaymentAmtTypeEnum
/api/operation/contract/queryContractStatusEnum
/api/operation/contract/queryContractTypeEnum
/api/operation/contract/queryLoanCompanyByContractCompany
/api/operation/contract/statisticsContract
/api/operation/contract/updateBasicInfoById
/api/operation/contract/updateContractById
/api/operation/contract/updateSignerById
/api/operation/loan/countReturnConfirmOfLoan
/api/operation/loan/insertLoanData
/api/operation/loan/queryBrokerageCompaniesFromLoan
/api/operation/loan/queryInsuranceCompaniesFromLoan
/api/operation/loan/queryLoanManageList
/api/operation/loan/queryStatusOfLoan
/api/operation/loan/updateLoanStatus
/api/operation/settlement/queryExcelNos
/api/operation/settlement/settlementEconomies
/api/operation/settlement/settlementList
/api/operation/statementDetail/insertSettlementData
/api/operation/statementDetail/queryDetailByStatementId
/api/operation/statementDetail/updateAddSettlementData
/api/operation/statementManage/exportPDF
/api/operation/statementManage/queryStatementList
/api/operation/statementManage/queryStatementOrderByCompanyId
/api/operation/statementManage/saveStatementData
/api/operation/statementManage/updateById
/api/operation/taxTicket/getTicketOfCountNumber
/api/operation/taxTicket/queryTaxTicketList
/api/operation/taxTicket/saveTaxTicket
/api/operation/taxTicket/updateTaxTicketById
/api/operation/taxTicketDetail/addTicketDetail
/api/operation/taxTicketDetail/changeTicketStatus
/api/operation/taxTicketDetail/exportTicketDetails
/api/operation/taxTicketDetail/queryTaxTicketDetail
/api/operation/taxTicketDetail/queryTicketDetailStatus
/api/operation/taxTicketDetail/queryTicketDetailTypes
/api/operation/taxTicketDetail/updateDetailByIds
```

### /api/insurance/  （56 个）

```
/api/insurance/agent/agentUpdate
/api/insurance/agent/create
/api/insurance/agent/descendantsExclusive?
/api/insurance/agent/details
/api/insurance/agent/getCurrentAgentDetails
/api/insurance/agent/invitationLink
/api/insurance/agent/list
/api/insurance/agent/selfCreate
/api/insurance/brokerageFirm/getBrokerageFirmById
/api/insurance/brokerageFirm/likeName
/api/insurance/brokerageFirm/list
/api/insurance/firm/add
/api/insurance/firm/delete
/api/insurance/firm/getById
/api/insurance/firm/like/name
/api/insurance/firm/query/list
/api/insurance/firm/update
/api/insurance/issuingPolicyLink/create
/api/insurance/issuingPolicyLink/delete
/api/insurance/issuingPolicyLink/list?
/api/insurance/issuingPolicyLink/queryAll
/api/insurance/nvi/downloadPolicy
/api/insurance/nvi/enum/certificateType
/api/insurance/nvi/enum/insuringDetailStatus
/api/insurance/nvi/enum/insuringStatus
/api/insurance/nvi/enum/policyStatus
/api/insurance/nvi/enum/relation
/api/insurance/nvi/enum/sex
/api/insurance/nvi/enum/userType
/api/insurance/nvi/exportPolicy
/api/insurance/nvi/query/applicant
/api/insurance/nvi/query/insurant
/api/insurance/nvi/query/insurants
/api/insurance/nvi/query/insuringDetails
/api/insurance/nvi/query/orders
/api/insurance/nvi/query/policies
/api/insurance/nvi/singleSurrender
/api/insurance/property/queryList
/api/insurance/statistics/queryInfo
/api/insurance/statistics/queryUserTypeInfo
/api/insurance/underInsuranceOrder/batchDelete
/api/insurance/underInsuranceOrder/batchDeleteByConditions
/api/insurance/underInsuranceOrder/list
/api/insurance/viOrder/stat
/api/insurance/viPolicy/detailed
/api/insurance/viPolicy/list
/api/insurance/viPolicyChange/batchSettlement
/api/insurance/viPolicyChange/detailed
/api/insurance/viPolicyChange/details?policyChangeId=
/api/insurance/viPolicyChange/exportExcel
/api/insurance/viPolicyChange/exportExcelMi
/api/insurance/viPolicyChange/exportExcelOld
/api/insurance/viPolicyChange/list
/api/insurance/viPolicyChange/list?
/api/insurance/viPolicyChange/settlement/status
/api/insurance/viPolicyChange/status
```

### /api/brokerage/  （23 个）

```
/api/brokerage/exportBrokerage
/api/brokerage/firm/add
/api/brokerage/firm/delete
/api/brokerage/firm/getById
/api/brokerage/firm/like/name
/api/brokerage/firm/query/list
/api/brokerage/firm/update
/api/brokerage/ifExistStatement
/api/brokerage/list
/api/brokerage/queryAllDistinctExcelNos
/api/brokerage/queryBrokerageCompanies
/api/brokerage/queryBrokerageListByLoanBatchNo
/api/brokerage/queryBrokerageListOfLoan
/api/brokerage/queryDistinctExcelNos
/api/brokerage/queryInsuranceCompanies
/api/brokerage/queryInsuranceFroms
/api/brokerage/querySettlementDataByExcelNo
/api/brokerage/updateBatch
/api/brokerage/updateBatchNoOfLoan
/api/brokerage/updateBatchToDeleteByExcelNo
/api/brokerage/updateBrokerageSettlement
/api/brokerage/updateLoanBatchNo
/api/brokerage/updateRow
```

### /api/user/  （17 个）

```
/api/user/authorized/role
/api/user/changePassword
/api/user/checkUserType
/api/user/info
/api/user/info/single/add
/api/user/info/single/delete
/api/user/info/single/update
/api/user/likeUser
/api/user/list/user/info
/api/user/logout
/api/user/master/list
/api/user/master/single/add
/api/user/master/single/delete
/api/user/master/single/update
/api/user/query/user/contain/role
/api/user/queryUserTypeEnum
/api/user/valid/ajax/account
```

### /api/authority/  （16 个）

```
/api/authority/add/interface/authority
/api/authority/add/menu/authority
/api/authority/add/role/authority
/api/authority/check/authority/name
/api/authority/list
/api/authority/query/by/interface
/api/authority/query/by/menu
/api/authority/query/by/role
/api/authority/query/not/condition
/api/authority/remove/interface/authority
/api/authority/remove/menu/authority
/api/authority/remove/role/authority
/api/authority/single/add
/api/authority/single/delete
/api/authority/single/update
/api/authority/type
```

### /api/role/  （9 个）

```
/api/role/authorized/user
/api/role/getBindUserType
/api/role/grant/role/authority
/api/role/list
/api/role/query/role/contain/authority
/api/role/query/role/contain/user
/api/role/single/add
/api/role/single/delete
/api/role/single/update
```

### /api/menu/  （8 个）

```
/api/menu/add
/api/menu/delete
/api/menu/grant/menu/authority
/api/menu/info
/api/menu/list
/api/menu/query/menu/contain/authority
/api/menu/update
/api/menu/validMenu
```

### /api/interface/  （7 个）

```
/api/interface/grant/interface/authority
/api/interface/list
/api/interface/query/interface/contain/authority
/api/interface/refreshInterfacePermissions
/api/interface/single/add
/api/interface/single/delete
/api/interface/single/update
```

### /api/agent/  （6 个）

```
/api/agent/deleteAgentCert
/api/agent/query/list
/api/agent/queryIdCardList
/api/agent/single/delete
/api/agent/single/update
/api/agent/singleGet
```

### /api/settlement/  （4 个）

```
/api/settlement/add
/api/settlement/change/use/status
/api/settlement/delete
/api/settlement/query/list
```

### /api/record/  （2 个）

```
/api/record/getRecordServicesType
/api/record/listInfo
```

### /api/life/  （1 个）

```
/api/life/limaShop
```

### /api/index/  （1 个）

```
/api/index/login
```

### /api/cronJobController/  （1 个）

```
/api/cronJobController/updateCapitalAndLoanData
```

