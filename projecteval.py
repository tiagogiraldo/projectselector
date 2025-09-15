from scipy.optimize import root

def npv(period_list:list, cf_list:list, i:float)->float:
    '''
    This function is used to estimate the net present value 
    from a list of cash flows, a list of the corresponding 
    periods to calculate the present value and an effective 
    interest rate.

    Input arguments:
        period_list: Period list from 0
        cf_list: Cash flow list from 0
        i: Effective interest rate

    NPV Criteria
    if NPV > 0, a project or investment will be profitable
    if NPV <=0, a project or investment will not be profitable

    NPV criteria is superior to IRR criteria
    '''

    p_len = len(period_list)
    cf_len = len(cf_list)
    assert p_len == cf_len, f"The length of the period list ({p_len}) must be equal to the length of the cash flow list ({cf_len})." 

    n_max=max(period_list) + 1 
    CFL = list(zip(period_list, cf_list))
       

    dcf = [x[1] / (1+i)**x[0] for x in CFL ]
    npv_ = sum(dcf)
        
    return npv_
    
def irr(initial_investment, period_list:list, cf_list:list)->float:
    '''
    iir: Internal Rate of Return.
        
    Input arguments:
        initial_investment: Cash flow at period zero
        period_list: Period list
        cf_list: Cash flow list.
        i: Discount Effective interest rate
        
    
    IRR rule: a project or investment can be worth pursuing if its IRR is greater than the minimum required rate of return, or hurdle rate.
        
    '''
      

    f = lambda x: initial_investment - npv(period_list, cf_list, x)

    irr_ = root(f, [0], tol=0.00000001)['x'][0]
        
    return irr_     

