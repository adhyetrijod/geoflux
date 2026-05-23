code = open('/Users/delphi7/Downloads/app (10).py').read()
# Check if it's the right file
if 'src.data_loader' in code:
    print("Wrong file - this is SafetyLens")
elif 'SupplyLens' in code:
    print("Correct file!")
    open('app.py','w').write(code)
else:
    print("Unknown file")
    print(code[:200])
