#!/usr/bin/env python3
"""
Production laws database - contains all Philippine architecture laws
This ensures production has the complete law database even without document files
"""

# Complete Philippine Architecture Laws Database
PRODUCTION_LAWS = [
    {
        'title': 'PD 1096 National Building Code of the Philippines (NBCP)',
        'code': 'PD 1096',
        'category': 'Building Laws',
        'description': 'The National Building Code of the Philippines establishes the minimum requirements for building design, construction, and maintenance.',
        'content': 'The National Building Code of the Philippines (PD 1096) is the primary law governing building construction in the Philippines. It establishes minimum requirements for building design, construction, and maintenance to ensure public safety, health, and welfare. This code covers all aspects of building construction including structural design, fire safety, accessibility, and environmental considerations.'
    },
    {
        'title': 'Accessibility Law (Batas Pambansa Bilang 344) BP344',
        'code': 'BP 344',
        'category': 'Accessibility Laws',
        'description': 'An Act to Enhance the Mobility of Disabled Persons by Requiring Certain Buildings, Institutions, Establishments and Public Utilities to Install Facilities and Other Devices.',
        'content': 'Batas Pambansa 344 (BP 344) requires certain buildings, institutions, establishments, and public utilities to install facilities and other devices to enhance the mobility of disabled persons. This law ensures that buildings are accessible to persons with disabilities through proper design and construction of ramps, elevators, accessible restrooms, and other facilities.'
    },
    {
        'title': 'RA 9514 Revised Fire Code Of The Philippines Of 2008',
        'code': 'PD 1185',
        'category': 'Fire Safety Laws',
        'description': 'The Fire Code of the Philippines establishes fire safety standards and requirements for buildings and structures.',
        'content': 'Presidential Decree 1185 (PD 1185) establishes the Fire Code of the Philippines, which provides for fire safety standards and requirements for buildings and structures to prevent fire incidents and ensure public safety. This includes requirements for fire exits, fire suppression systems, fire alarms, and fire safety equipment.'
    },
    {
        'title': 'PD 856 Sanitation Code',
        'code': 'PD 856',
        'category': 'Health and Sanitation Laws',
        'description': 'The Sanitation Code of the Philippines establishes health and sanitation standards for buildings and establishments.',
        'content': 'Presidential Decree 856 (PD 856) establishes the Sanitation Code of the Philippines, which provides for health and sanitation standards for buildings and establishments to protect public health. This includes requirements for water supply, waste disposal, ventilation, and other health-related building features.'
    },
    {
        'title': 'PD 957 THE SUBDIVISION AND CONDOMINIUM BUYERS\' PROTECTIVE DECREE',
        'code': 'PD 957',
        'category': 'Housing and Land Use Laws',
        'description': 'Provides for the regulation of subdivision and condominium development and protects buyers.',
        'content': 'Presidential Decree 957 regulates the development of subdivisions and condominiums in the Philippines. It establishes requirements for developers, protects buyers\' rights, and ensures proper planning and development of residential communities.'
    },
    {
        'title': 'Updated 2016 Revised Irr Of Ra No. 9184 As Of 19 July 2024',
        'code': 'RA 9184',
        'category': 'Government Procurement Laws',
        'description': 'The Government Procurement Reform Act and its implementing rules and regulations.',
        'content': 'Republic Act 9184 (RA 9184) establishes the Government Procurement Reform Act, which provides for the modernization, standardization, and regulation of government procurement activities. This affects architectural services and construction projects funded by the government.'
    },
    {
        'title': 'Revised Fire Code Of The Philippines Of 2008',
        'code': 'RA 9514',
        'category': 'Fire Safety Laws',
        'description': 'The revised fire code that updates and enhances fire safety requirements.',
        'content': 'Republic Act 9514 (RA 9514) provides for the Revised Fire Code of the Philippines, which updates and enhances fire safety requirements for buildings and structures. This law strengthens fire prevention and suppression measures.'
    },
    {
        'title': 'Republic Act 10066 National Cultural Heritage Act of 2009',
        'code': 'RA 10066',
        'category': 'Cultural Heritage Laws',
        'description': 'An Act providing for the protection and conservation of the national cultural heritage.',
        'content': 'Republic Act 10066 (RA 10066) provides for the protection and conservation of the national cultural heritage. This law affects architectural practice when working with heritage buildings and cultural sites.'
    },
    {
        'title': 'ARCHITECT\'S NATIONAL CODE',
        'code': 'ARCHITECTS NATIONAL CODE',
        'category': 'Professional Practice Laws',
        'description': 'The national code of ethics and standards for architects.',
        'content': 'The Architect\'s National Code establishes the ethical standards and professional conduct requirements for architects in the Philippines. It defines the responsibilities and obligations of architects in their practice.'
    },
    {
        'title': 'Enhanced National Greening Program (Executive Order 26 of 2011 and Executive Order 193 of 2015)',
        'code': 'EO 26',
        'category': 'Environmental Laws',
        'description': 'Executive orders establishing the national greening program for environmental protection.',
        'content': 'Executive Order 26 and 193 establish the Enhanced National Greening Program, which promotes environmental protection and sustainable development. This affects architectural practice in terms of green building design and environmental considerations.'
    },
    {
        'title': 'Sustainable Finance Policy Framework of 2020',
        'code': 'UNKNOWN',
        'category': 'Environmental Laws',
        'description': 'Framework for sustainable finance and green building investments.',
        'content': 'The Sustainable Finance Policy Framework of 2020 provides guidelines for sustainable finance and green building investments. This framework supports environmentally sustainable architectural and construction practices.'
    },
    {
        'title': 'Executive Orders no. 43 and no. 24 on the Cabinet Cluster on Climate Change Adaptation and Mitigation',
        'code': 'EO 43',
        'category': 'Climate Change Laws',
        'description': 'Executive orders establishing climate change adaptation and mitigation measures.',
        'content': 'Executive Orders 43 and 24 establish the Cabinet Cluster on Climate Change Adaptation and Mitigation. These orders affect architectural practice in terms of climate-resilient design and sustainable construction practices.'
    },
    {
        'title': 'STANDARDS OF PROFESSIONAL PRACTICE (SPP) THE ARCHITECTURE LAW',
        'code': 'RA 9266',
        'category': 'Professional Practice Laws',
        'description': 'An Act Providing for a More Responsive and Comprehensive Regulation for the Registration, Licensing and Practice of Architecture.',
        'content': 'Republic Act 9266 (RA 9266) provides for the regulation of the practice of architecture in the Philippines, including the registration, licensing, and practice of architects. This law establishes the Standards of Professional Practice (SPP) for architects.'
    },
    {
        'title': 'National Museum Act of 1998',
        'code': 'NATIONAL MUSEUM ACT',
        'category': 'Cultural Heritage Laws',
        'description': 'An Act providing for the establishment and management of the National Museum.',
        'content': 'The National Museum Act of 1998 provides for the establishment and management of the National Museum. This law affects architectural practice when working with museum buildings and cultural institutions.'
    },
    {
        'title': 'Presidential Decree 374 amending certain sections of Republic Act 4846',
        'code': 'PRESIDENTIAL DECREE 374',
        'category': 'Cultural Heritage Laws',
        'description': 'Presidential decree amending the cultural heritage law.',
        'content': 'Presidential Decree 374 amends certain sections of Republic Act 4846, which deals with cultural heritage protection. This affects architectural practice when working with heritage buildings and cultural sites.'
    },
    {
        'title': 'Republic Act No. 8371 The Indigenous Peoples\' Rights Act of 1997',
        'code': 'RA 8371',
        'category': 'Indigenous Peoples Laws',
        'description': 'An Act to recognize, protect and promote the rights of Indigenous Cultural Communities/Indigenous Peoples.',
        'content': 'Republic Act 8371 (RA 8371) recognizes, protects and promotes the rights of Indigenous Cultural Communities/Indigenous Peoples. This law affects architectural practice when working in areas with indigenous communities and their cultural heritage.'
    },
    {
        'title': 'Revised IRR of RA No. 9184 THE GOVERNMENT PROCUREMENT REFORM ACT',
        'code': 'RA 9184 IRR',
        'category': 'Government Procurement Laws',
        'description': 'The implementing rules and regulations of the Government Procurement Reform Act.',
        'content': 'The Revised Implementing Rules and Regulations of RA 9184 provide detailed guidelines for government procurement activities. This affects architectural services and construction projects funded by the government.'
    },
    {
        'title': 'Republic Act No. 9285 Alternative Dispute Resolution Act of 2004',
        'code': 'RA 9285',
        'category': 'Dispute Resolution Laws',
        'description': 'An Act to institutionalize the use of an Alternative Dispute Resolution System in the Philippines.',
        'content': 'Republic Act 9285 (RA 9285) institutionalizes the use of Alternative Dispute Resolution (ADR) systems in the Philippines. This law affects architectural practice in terms of dispute resolution mechanisms for construction and design conflicts.'
    },
    {
        'title': 'UAP DOCUMENT 301 GENERAL CONDITIONS',
        'code': 'UAP DOCUMENT 301',
        'category': 'Professional Practice Laws',
        'description': 'General conditions for architectural services as established by the United Architects of the Philippines.',
        'content': 'UAP Document 301 establishes the general conditions for architectural services in the Philippines. This document defines the standard terms and conditions for architectural practice, including scope of services, responsibilities, and professional obligations.'
    }
]

def get_production_laws():
    """Get the complete list of production laws"""
    return PRODUCTION_LAWS
