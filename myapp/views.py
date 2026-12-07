from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.http import HttpResponseRedirect
import datetime
from django.utils import timezone
from datetime import timedelta

from django.db.models import Sum
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from .models import login_table,Vehicle, Area,City,State,Booking,Complaint,Feedback,ChatMessage



from django.contrib import messages

def index(request):
    try:
        uid = request.session['log_id']
        userdata = login_table.objects.get(id=uid)
        Owner = False
        if userdata.usertype == "Lessor":
            Owner = True
            print(userdata.usertype)

        statedetail = State.objects.all()
        citydetail = City.objects.all()
        areadetail = Area.objects.all()

        allcardata = Vehicle.objects.filter(vendor__is_verified=True)


        context = {
            'userdata': userdata,
            'Owner': Owner,
            'statedetail': statedetail,
            'citydetail': citydetail,
            'areadetail': areadetail,
            'allcardata': allcardata,
        }

        return render(request, 'index.html', context)

    except:
        pass
    statedetail = State.objects.all()
    citydetail = City.objects.all()
    areadetail = Area.objects.all()

    allcardata = Vehicle.objects.filter(vendor__is_verified=True)

    context = {
        'statedetail': statedetail,
        'citydetail': citydetail,
        'areadetail': areadetail,
        'allcardata': allcardata,
    }

    return render(request,'index.html', context)

def login(request):
    try:
        uid = request.session['log_id']
        userdata = login_table.objects.get(id=uid)
        Owner = False
        if userdata.usertype == "Lessor":
            Owner = True
            print(userdata.usertype)

        statedetail = State.objects.all()
        citydetail = City.objects.all()
        areadetail = Area.objects.all()


        context = {
            'userdata': userdata,
            'Owner': Owner,
            'statedetail': statedetail,
            'citydetail': citydetail,
            'areadetail': areadetail,
        }

        return render(request, 'login.html', context)

    except:
        pass
    return render(request,'login.html')

def signup(request):
    try:
        uid = request.session['log_id']
        userdata = login_table.objects.get(id=uid)
        Owner = False
        if userdata.usertype == "Lessor":
            Owner = True
            print(userdata.usertype)

        statedetail = State.objects.all()
        citydetail = City.objects.all()
        areadetail = Area.objects.all()


        context = {
            'userdata': userdata,
            'Owner': Owner,
            'statedetail': statedetail,
            'citydetail': citydetail,
            'areadetail': areadetail,
        }

        return render(request, 'signup.html', context)

    except:
        pass
    return render(request,'signup.html')

def viewdata(request):
    if request.method == 'POST':
        name = request.POST.get("name")
        email = request.POST.get("email")
        phone = request.POST.get("phone")
        password = request.POST.get("password")
        dob = request.POST.get("dob")
        role = request.POST.get("usertype")
        address = request.POST.get("address")
        file = request.FILES.get('pp')
        license_file = request.FILES.get('license')
        adhar_file = request.FILES.get('adhar_card')

        # Age validation: Must be at least 18 years old
        if dob:
            try:
                from datetime import datetime, date
                birth_date = datetime.strptime(dob, "%Y-%m-%d").date()
                today = date.today()
                age = today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
                if age < 18:
                    messages.error(request, 'You must be at least 18 years old to register.')
                    return HttpResponseRedirect(request.META.get('HTTP_REFERER') or '/signup')
            except (ValueError, TypeError):
                messages.error(request, 'Please enter a valid Date of Birth.')
                return HttpResponseRedirect(request.META.get('HTTP_REFERER') or '/signup')

        try:
            alllogins = login_table.objects.get(email_id=email)
        except login_table.DoesNotExist:
            alllogins = None

        if alllogins is None:
            logindata = login_table(
                name=name,
                email_id=email,
                phone_no=phone,
                password=password,
                photo=file,
                license=license_file,
                adhar_card=adhar_file,
                dob=dob,
                address=address,
                usertype=role,
                comments="Account Created",
            )
            logindata.save()

            request.session['log_user'] = logindata.email_id
            request.session['log_id'] = logindata.id
            request.session['usertype'] = logindata.usertype
            request.session['is_superuser'] = False
            request.session.save()

            messages.success(request, 'Account Created Successfully! Welcome to Royal Cars.')
            return redirect('index')
        else:
            messages.error(request, 'Account already exist with same email')
            return HttpResponseRedirect(request.META.get('HTTP_REFERER') or '/signup')
    else:
        messages.error(request, 'error occured')

    return HttpResponseRedirect(request.META.get('HTTP_REFERER') or '/signup')

def checklogin(request):
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '').strip()

        # 1. First, check Django auth User by email and password for superuser / staff credentials
        from django.contrib.auth.models import User
        from django.contrib.auth import authenticate, login as auth_login
        import datetime

        auth_user = authenticate(request, username=email, password=password)
        if auth_user is None:
            user_match = User.objects.filter(email__iexact=email).first()
            if user_match and user_match.check_password(password):
                auth_user = user_match

        if auth_user is not None and (auth_user.is_superuser or auth_user.is_staff):
            auth_login(request, auth_user)
            request.session['is_superuser'] = True
            request.session['log_user'] = auth_user.email or auth_user.username
            request.session.save()
            messages.success(request, f"Welcome to the Admin Panel, {auth_user.email or auth_user.username}!")
            return redirect('admin_dashboard')

        # 2. Check login_table (normal users, lessors, lessees, or custom admin)
        try:
            user = login_table.objects.filter(email_id__iexact=email, password=password).first()
        except Exception:
            user = None

        if user is not None:
            request.session['log_user'] = user.email_id
            request.session['log_id'] = user.id
            request.session['usertype'] = user.usertype

            if user.usertype == "Admin" or "admin" in user.comments.lower():
                request.session['is_superuser'] = True
                request.session.save()
                messages.success(request, f"Welcome to the Admin Panel, {user.name}!")
                return redirect('admin_dashboard')

            request.session['is_superuser'] = False
            request.session.save()
            print("successfully logged in")
            messages.success(request, 'Successfully Logged In')
            return redirect(index)

        else:
            print("not logged in")
            messages.error(request, 'Invalid Email or Password')
            return HttpResponseRedirect(request.META.get('HTTP_REFERER') or '/login')

def logout(request):
    try:
        if 'log_user' in request.session:
            del request.session['log_user']
        if 'log_id' in request.session:
            del request.session['log_id']
        if 'is_superuser' in request.session:
            del request.session['is_superuser']
        if 'usertype' in request.session:
            del request.session['usertype']
        from django.contrib.auth import logout as auth_logout
        auth_logout(request)
        messages.success(request, 'Logged Out')
    except Exception:
        pass

    return redirect(index)

def profile(request):
    try:
        uid = request.session['log_id']
        userdata = login_table.objects.get(id=uid)
        Owner = False
        if userdata.usertype == "Lessor":
            Owner = True
            print(userdata.usertype)

        statedetail = State.objects.all()
        citydetail = City.objects.all()
        areadetail = Area.objects.all()


        try:
            profiledata = login_table.objects.get(id=uid)
        except login_table.DoesNotExist:
            profiledata = None

        context = {
            'userdata': userdata,
            'Owner': Owner,
            'profiledata': profiledata,
            'statedetail': statedetail,
            'citydetail': citydetail,
            'areadetail': areadetail,
        }

        return render(request, 'profile.html', context)

    except:
        pass
    return render(request,'profile.html')


def forgotpasswordpage(request):
    try:
        uid = request.session['log_id']
        userdata = login_table.objects.get(id=uid)

        Owner = False
        if userdata.usertype == "Lessor":
            Owner = True
            print(userdata.usertype)

        context = {
            'userdata': userdata,
            'Owner': Owner,
        }

        return render(request, 'index.html', context)

    except:
        pass
    return render(request,'forgotpasswordpage.html')



def forgotpassword(request):
    if request.method == 'POST':
        username = request.POST.get('email', '').strip()

        try:
            user = login_table.objects.get(email_id=username)
        except login_table.DoesNotExist:
            user = None

        if user is not None:
            #################### Password Generation ##########################
            import random
            letters = ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h', 'i', 'j', 'k', 'l', 'm', 'n', 'o', 'p', 'q', 'r', 's',
                       't', 'u', 'v', 'w', 'x', 'y', 'z', 'A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L',
                       'M', 'N', 'O', 'P', 'Q', 'R', 'S', 'T', 'U', 'V', 'W', 'X', 'Y', 'Z']
            numbers = ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9']
            symbols = ['!', '#', '$', '%', '&', '(', ')', '*', '+']

            nr_letters = 6
            nr_symbols = 1
            nr_numbers = 3
            password_list = []

            for char in range(1, nr_letters + 1):
                password_list.append(random.choice(letters))

            for char in range(1, nr_symbols + 1):
                password_list += random.choice(symbols)

            for char in range(1, nr_numbers + 1):
                password_list += random.choice(numbers)

            random.shuffle(password_list)
            password = "".join(password_list)

            msg = (
                f"Hello {user.name},\n\n"
                f"You requested a password reset for your Royal Cars account.\n\n"
                f"Your temporary password is: {password}\n\n"
                f"Please log in and change your password immediately from your profile page.\n\n"
                f"Regards,\n"
                f"Royal Cars Team"
            )

            ############ code for sending mail ########################
            from django.core.mail import send_mail
            from django.conf import settings
            import logging
            logger = logging.getLogger(__name__)

            sender_email = getattr(settings, 'EMAIL_HOST_USER', 'pateldeva0165@gmail.com')

            try:
                send_mail(
                    'Your New Password - Royal Cars',
                    msg,
                    sender_email,
                    [username],
                    fail_silently=False,
                )

                # Update the password in model only if mail was successfully sent
                user.password = password
                user.save(update_fields=['password'])

                messages.success(request, 'A new password has been sent to your registered email.')
                return redirect('/login')
            except Exception as e:
                logger.error(f"Error sending forgot password email: {e}")
                messages.error(request, 'Unable to send email. Please check server email configuration or try again later.')
                return redirect('/forgotpasswordpage')
        else:
            messages.error(request, 'No account found with this email address.')
            return redirect('/forgotpasswordpage')
    return redirect('/forgotpasswordpage')


def changepwdpage(request):
    try:
        uid = request.session['log_id']
        userdata = login_table.objects.get(id=uid)

        Owner = False
        if userdata.usertype == "Lessor":
            Owner = True
            print(userdata.usertype)

        context = {
            'userdata': userdata,
            'Owner': Owner,
        }

        return render(request, "changepwdpage.html", context)
    except:
        return render(request, "changepwdpage.html")

def changepwd(request):
    uid = request.session['log_id']
    userdata = login_table.objects.get(id=uid)
    try:
        pwd = userdata.password
        if request.method == "POST":
            oldpwd = request.POST.get("old")
            newpwd = request.POST.get("password1")
            confirmpwd = request.POST.get("password2")

            if oldpwd == pwd:
                if newpwd == confirmpwd:
                    userdata.password = newpwd
                    userdata.save()
                    messages.success(request, 'Password Updated Successfully.')
                    del request.session['log_id']
                    return redirect(login)
                else:
                    messages.error(request, "New Password and confirm not same")
                    return redirect(changepwdpage)
            else:
                messages.error(request, "Invalid Old Password")
                return redirect(changepwdpage)

    except userdata.DoesNotExist:
        messages.error(request, 'This account does not exist.')
        return redirect(index)

    return render(request, "index.html") # , context



def postacar(request):
    try:
        uid = request.session['log_id']
        userdata = login_table.objects.get(id=uid)
        Owner = False
        if userdata.usertype == "Lessor":
            Owner = True
            print(userdata.usertype)

        statedetail = State.objects.all()
        citydetail = City.objects.all()
        areadetail = Area.objects.all()


        context = {
            'userdata': userdata,
            'Owner': Owner,
            'statedetail': statedetail,
            'citydetail': citydetail,
            'areadetail': areadetail,
        }

        return render(request, 'postacar.html', context)

    except:
        pass
    return render(request,'postacar.html')

def addacar(request):
    uid = request.session['log_id']
    if request.method == 'POST':
        cname = request.POST.get("cname")
        model = request.POST.get("model")
        modelyear = request.POST.get("modelyear")
        rent = request.POST.get("rent")
        address = request.POST.get("address")
        areaname = request.POST.get("area")
        cityname = request.POST.get("city")
        statename = request.POST.get("state")
        file = request.FILES['vp']
        rc = request.FILES['rc']


        addvehicle = Vehicle(vendor=login_table(id=uid),company=cname, model_name=model ,model_year=modelyear, rent_perday=rent, location=address, model_photo=file,
                                        rc_book=rc,city=City(id=cityname), state=State(id=statename), area=Area(id=areaname))
        addvehicle.save()
        messages.success(request, 'Vehicle Added Successfully.')
        return HttpResponseRedirect(request.META.get('HTTP_REFERER'))
    else:
        messages.error(request, 'error occured')
        return HttpResponseRedirect(request.META.get('HTTP_REFERER'))

def mycars(request):
    try:
        uid = request.session['log_id']
        userdata = login_table.objects.get(id=uid)
        Owner = False
        if userdata.usertype == "Lessor":
            Owner = True
            print(userdata.usertype)

        statedetail = State.objects.all()
        citydetail = City.objects.all()
        areadetail = Area.objects.all()

        mycardata = Vehicle.objects.filter(vendor=login_table(id=uid))


        context = {
            'userdata': userdata,
            'Owner': Owner,
            'statedetail': statedetail,
            'citydetail': citydetail,
            'areadetail': areadetail,
            'mycardata': mycardata,
        }

        return render(request, 'mycars.html', context)

    except:
        pass
    return render(request,'mycars.html')

def allcars(request):
    try:
        uid = request.session['log_id']
        userdata = login_table.objects.get(id=uid)
        Owner = False
        if userdata.usertype == "Lessor":
            Owner = True
            print(userdata.usertype)

        statedetail = State.objects.all()
        citydetail = City.objects.all()
        areadetail = Area.objects.all()

        allcardata = Vehicle.objects.filter(vendor__is_verified=True)

        page = request.GET.get('page', 1)
        paginator = Paginator(allcardata, 3)  # Set the number of items per page
        try:
            allcardata = paginator.page(page)
        except PageNotAnInteger:
            allcardata = paginator.page(1)
        except EmptyPage:
            allcardata = paginator.page(paginator.num_pages)

        context = {
            'userdata': userdata,
            'Owner': Owner,
            'statedetail': statedetail,
            'citydetail': citydetail,
            'areadetail': areadetail,
            'allcardata': allcardata,
            'paginator': paginator,
            'page': int(page),

        }

        return render(request, 'allcars.html', context)

    except:
        pass
    statedetail = State.objects.all()
    citydetail = City.objects.all()
    areadetail = Area.objects.all()

    allcardata = Vehicle.objects.filter(vendor__is_verified=True)

    page = request.GET.get('page', 1)
    paginator = Paginator(allcardata, 3)  # Set the number of items per page
    try:
        allcardata = paginator.page(page)
    except PageNotAnInteger:
        allcardata = paginator.page(1)
    except EmptyPage:
        allcardata = paginator.page(paginator.num_pages)

    context = {
        'statedetail': statedetail,
        'citydetail': citydetail,
        'areadetail': areadetail,
        'allcardata': allcardata,
        'paginator': paginator,
        'page': int(page),
    }
    return render(request,'allcars.html', context)

def viewcar(request, cid):
    try:
        uid = request.session['log_id']
        userdata = login_table.objects.get(id=uid)
        Owner = False
        if userdata.usertype == "Lessor":
            Owner = True
            print(userdata.usertype)

        statedetail = State.objects.all()
        citydetail = City.objects.all()
        areadetail = Area.objects.all()

        try:
            cardata = Vehicle.objects.get(id=cid)
            carownerid = cardata.vendor.id

            Mycar = False
            if carownerid == uid:
                Mycar = True

            context = {
                'userdata': userdata,
                'Owner': Owner,
                'statedetail': statedetail,
                'citydetail': citydetail,
                'areadetail': areadetail,
                'cardata': cardata,
                'Mycar': Mycar,
            }

            return render(request, 'viewcar.html', context)
        except:
            pass
    except:
        pass
    statedetail = State.objects.all()
    citydetail = City.objects.all()
    areadetail = Area.objects.all()

    try:
        cardata = Vehicle.objects.get(id=cid)

        context = {
            'statedetail': statedetail,
            'citydetail': citydetail,
            'areadetail': areadetail,
            'cardata': cardata,
        }
        return render(request, 'viewcar.html', context)

    except:
        pass

    return redirect('/mycars')

def updatecardetails(request):
    try:
        uid = request.session['log_id']

        carid = request.POST.get("carid")
        cname = request.POST.get("cname")
        model = request.POST.get("model")
        modelyear = request.POST.get("modelyear")
        rent = request.POST.get("rent")
        address = request.POST.get("address")
        areaname = request.POST.get("area")
        cityname = request.POST.get("city")
        statename = request.POST.get("state")
        fetcharea = Area.objects.get(name=areaname)
        fetchcity = City.objects.get(name=cityname)
        fetchstate = State.objects.get(name=statename)

        vehdata = Vehicle.objects.get(id=carid)

        vehdata.company = cname
        vehdata.model_name = model
        vehdata.model_year = modelyear
        vehdata.rent_perday = rent
        vehdata.location = address
        vehdata.area = fetcharea
        vehdata.city = fetchcity
        vehdata.state = fetchstate

        if 'vp' in request.FILES:
            file = request.FILES["vp"]
            vehdata.model_photo = file

        if 'rc' in request.FILES:
            rcfile = request.FILES["rc"]
            vehdata.rc_book = rcfile

        vehdata.save()

        messages.success(request, 'Your Car details has been updated successfully.')
        return HttpResponseRedirect(request.META.get('HTTP_REFERER'))  # Redirect to the user's profile page after update

    except vehdata.DoesNotExist:
        vehdata = None
    messages.error(request, 'Failed to update')
    return HttpResponseRedirect(request.META.get('HTTP_REFERER'))

def removecar(request, rcid):
    myveh = Vehicle.objects.get(id=rcid)

    try:
        bookingdata = Booking.objects.filter(vehicle=myveh)
    except Booking.DoesNotExist:
        bookingdata = None

    if bookingdata.exists():
        messages.error(request, 'You Can not remove this vehicle as there are confirmed booking for this.')
    else:
        Vehicle.objects.get(id=rcid).delete()
        messages.error(request, 'Car Removed')

    return HttpResponseRedirect(request.META.get('HTTP_REFERER'))


def bookcar(request):
    uid = request.session.get('log_id')
    if not uid:
        messages.error(request, 'Please log in to book a vehicle.')
        return redirect('login')

    try:
        booking_user = login_table.objects.get(id=uid)
    except login_table.DoesNotExist:
        messages.error(request, 'User account not found.')
        return redirect('login')

    if not booking_user.is_verified:
        messages.error(request, 'Your profile is not verified. Please contact the admin to verify your profile before booking.')
        return HttpResponseRedirect(request.META.get('HTTP_REFERER') or '/')

    if request.method == 'POST':
        booking_from = request.POST.get("bookingfrom")
        paymentmode = request.POST.get("payment")
        booking_to = request.POST.get("bookingto")
        totalAmount = request.POST.get("totalAmount")
        vehicle_id = request.POST.get("carid")  # Adjust accordingly
        print(totalAmount)
        try:
            vehicle = Vehicle.objects.get(id=vehicle_id)
        except Vehicle.DoesNotExist:
            messages.error(request, 'Invalid vehicle ID.')
            return HttpResponseRedirect(request.META.get('HTTP_REFERER'))


        # Check for overlapping bookings
        overlapping_bookings = Booking.objects.filter(
            vehicle=vehicle,
            booking_from__lt=booking_to,
            booking_to__gt=booking_from
        )

        if overlapping_bookings.exists():
            messages.error(request, 'This vehicle has already been booked during the selected duration.')
            return HttpResponseRedirect(request.META.get('HTTP_REFERER'))

        if paymentmode == "online":

            # Your existing logic to handle successful booking
            booking = Booking.objects.create(
                user=login_table(id=uid),
                vehicle=vehicle,
                booking_from=booking_from,
                booking_to=booking_to,
                is_confirmed=False,
                payment_mode=paymentmode,
                booking_amount=totalAmount,
                payment_status="Done"
            )
        else:
            booking = Booking.objects.create(
                user=login_table(id=uid),
                vehicle=vehicle,
                booking_from=booking_from,
                booking_to=booking_to,
                is_confirmed=False,
                payment_mode=paymentmode,
                booking_amount=totalAmount,
                payment_status="Pending"
            )

        messages.success(request, 'Booking submitted successfully! Waiting for admin approval.')
        return HttpResponseRedirect(request.META.get('HTTP_REFERER'))

    else:
        messages.error(request, 'Invalid request method.')
        return HttpResponseRedirect(request.META.get('HTTP_REFERER'))

def ownerbookings(request):
    try:
        uid = request.session['log_id']
        userdata = login_table.objects.get(id=uid)
        Owner = False
        if userdata.usertype == "Lessor":
            Owner = True
            print(userdata.usertype)

        statedetail = State.objects.all()
        citydetail = City.objects.all()
        areadetail = Area.objects.all()

        mycardata = Vehicle.objects.filter(vendor=login_table(id=uid))
        print(mycardata)

        try:
            bookingdata = Booking.objects.filter(vehicle__in=mycardata)
        except Booking.DoesNotExist:
            bookingdata = None
        print(bookingdata)

        context = {
            'userdata': userdata,
            'Owner': Owner,
            'statedetail': statedetail,
            'citydetail': citydetail,
            'areadetail': areadetail,
            'bookingdata': bookingdata,
        }

        return render(request, 'ownerbookings.html', context)

    except:
        pass
    return render(request,'ownerbookings.html')


def userbookings(request):
    try:
        uid = request.session['log_id']
        userdata = login_table.objects.get(id=uid)
        Owner = False
        if userdata.usertype == "Lessor":
            Owner = True
            print(userdata.usertype)

        statedetail = State.objects.all()
        citydetail = City.objects.all()
        areadetail = Area.objects.all()

        try:
            bookingdata = Booking.objects.filter(user=login_table(id=uid))
        except Booking.DoesNotExist:
            bookingdata = None
        print(bookingdata)

        context = {
            'userdata': userdata,
            'Owner': Owner,
            'statedetail': statedetail,
            'citydetail': citydetail,
            'areadetail': areadetail,
            'bookingdata': bookingdata,
        }

        return render(request, 'userbookings.html', context)

    except:
        pass
    return render(request,'userbookings.html')


def cancelbooking(request, booking_id):
    try:
        booking = Booking.objects.get(id=booking_id)

        # Calculate the difference between current time and booking_from
        time_difference = booking.booking_from - timezone.now()

        # Check if the difference is at least 24 hours (86400 seconds)
        if time_difference.total_seconds() >= 86400:
            # Allow cancellation

            # Add your cancellation logic here
            # For example, you can update the booking status to canceled:
            booking.cancellation_status = "Cancelled"  # Assuming the booking is canceled offline
            booking.save()
            messages.success(request, 'Booking Cancelled.')
            # Redirect to a success page or display a success message
            return HttpResponseRedirect(request.META.get('HTTP_REFERER'))
        else:
            # Disallow cancellation
            messages.error(request, 'Booking can be cancelled only before 24 hours of the booking date.')
            # Redirect to a page indicating that the booking cannot be canceled
            return HttpResponseRedirect(request.META.get('HTTP_REFERER'))

    except Booking.DoesNotExist:
        messages.error(request, 'Error Occured fetching object.')
        # Handle the case when the booking with the given ID does not exist
        return HttpResponseRedirect(request.META.get('HTTP_REFERER'))


def givefeedback(request):
    try:
        uid = request.session['log_id']
        userdata = login_table.objects.get(id=uid)
        Owner = False
        if userdata.usertype == "Lessor":
            Owner = True
            print(userdata.usertype)

        statedetail = State.objects.all()
        citydetail = City.objects.all()
        areadetail = Area.objects.all()

        current_date = timezone.now()

        completed_bookings = Booking.objects.filter(user=login_table(id=uid), booking_to__lt=current_date)

        context = {
            'userdata': userdata,
            'Owner': Owner,
            'statedetail': statedetail,
            'citydetail': citydetail,
            'areadetail': areadetail,
            'completed_bookings': completed_bookings,
        }

        return render(request, 'givefeedback.html', context)

    except:
        pass
    return render(request,'givefeedback.html')

def submitfeedback(request):
    if request.method == 'POST':
        uid = request.session['log_id']
        booking_id = request.POST.get("booking_id")
        comment = request.POST.get("comment")
        star_rating = request.POST.get("star_rating")

        bookingobj = Booking.objects.get(id=booking_id)
        fetchvehid = bookingobj.vehicle.id



        savefeedback = Feedback(user=login_table(id=uid),vehicle=Vehicle(id=fetchvehid), rating=star_rating ,comment=comment)
        savefeedback.save()
        messages.success(request, 'Feedback Received.')
        return HttpResponseRedirect(request.META.get('HTTP_REFERER'))
    else:
        messages.error(request, 'error occured')
        return HttpResponseRedirect(request.META.get('HTTP_REFERER'))

def complain(request):
    try:
        uid = request.session['log_id']
        userdata = login_table.objects.get(id=uid)
        Owner = False
        if userdata.usertype == "Lessor":
            Owner = True
            print(userdata.usertype)

        statedetail = State.objects.all()
        citydetail = City.objects.all()
        areadetail = Area.objects.all()

        current_date = timezone.now()

        completed_bookings = Booking.objects.filter(user=login_table(id=uid), booking_to__lt=current_date)

        context = {
            'userdata': userdata,
            'Owner': Owner,
            'statedetail': statedetail,
            'citydetail': citydetail,
            'areadetail': areadetail,
            'completed_bookings': completed_bookings,
        }

        return render(request, 'complain.html', context)

    except:
        pass
    return render(request,'complain.html')

def submitcomplain(request):
    if request.method == 'POST':
        uid = request.session['log_id']
        booking_id = request.POST.get("booking_id")
        comment = request.POST.get("comment")


        bookingobj = Booking.objects.get(id=booking_id)
        fetchvehid = bookingobj.vehicle.id


        savefeedback = Complaint(user=login_table(id=uid),vehicle=Vehicle(id=fetchvehid),description=comment)
        savefeedback.save()
        messages.success(request, 'Your Complaint is Received. We will work on it and get back to you.')
        return HttpResponseRedirect(request.META.get('HTTP_REFERER'))
    else:
        messages.error(request, 'error occured')
        return HttpResponseRedirect(request.META.get('HTTP_REFERER'))

def about(request):
    try:
        uid = request.session['log_id']
        userdata = login_table.objects.get(id=uid)
        Owner = False
        if userdata.usertype == "Lessor":
            Owner = True
            print(userdata.usertype)

        statedetail = State.objects.all()
        citydetail = City.objects.all()
        areadetail = Area.objects.all()

        context = {
            'userdata': userdata,
            'Owner': Owner,
            'statedetail': statedetail,
            'citydetail': citydetail,
            'areadetail': areadetail,
        }

        return render(request, 'about.html', context)

    except:
        pass
    statedetail = State.objects.all()
    citydetail = City.objects.all()
    areadetail = Area.objects.all()


    context = {
        'statedetail': statedetail,
        'citydetail': citydetail,
        'areadetail': areadetail,
    }
    return render(request,'about.html', context)


def contact(request):
    try:
        uid = request.session['log_id']
        userdata = login_table.objects.get(id=uid)
        Owner = False
        if userdata.usertype == "Lessor":
            Owner = True
            print(userdata.usertype)

        statedetail = State.objects.all()
        citydetail = City.objects.all()
        areadetail = Area.objects.all()

        context = {
            'userdata': userdata,
            'Owner': Owner,
            'statedetail': statedetail,
            'citydetail': citydetail,
            'areadetail': areadetail,
        }

        return render(request, 'contact.html', context)

    except:
        pass
    statedetail = State.objects.all()
    citydetail = City.objects.all()
    areadetail = Area.objects.all()


    context = {
        'statedetail': statedetail,
        'citydetail': citydetail,
        'areadetail': areadetail,
    }
    return render(request,'contact.html', context)

def submitcontact(request):
    if request.method == 'POST':
        name = request.POST.get("name")
        email = request.POST.get("email")
        subject = request.POST.get("subject")
        message = request.POST.get("message")

 
        from .models import Contactus
        savecontact = Contactus(name=name,email=email,subject=subject,message=message)
        savecontact.save()
        messages.success(request, 'Response Recorded')
        return HttpResponseRedirect(request.META.get('HTTP_REFERER'))
    else:
        messages.error(request, 'error occured')
        return HttpResponseRedirect(request.META.get('HTTP_REFERER'))


def searchcar(request):
    if request.method == 'POST':
        area = request.POST.get("area")
        city = request.POST.get("city")
        state = request.POST.get("state")

    fetchveh = Vehicle.objects.filter(area=Area(id=area), city=City(id=city), state=State(id=state), vendor__is_verified=True)

    try:
        uid = request.session['log_id']
        userdata = login_table.objects.get(id=uid)
        Owner = False
        if userdata.usertype == "Lessor":
            Owner = True
            print(userdata.usertype)

        statedetail = State.objects.all()
        citydetail = City.objects.all()
        areadetail = Area.objects.all()

        context = {
            'userdata': userdata,
            'Owner': Owner,
            'fetchveh': fetchveh,
            'statedetail': statedetail,
            'citydetail': citydetail,
            'areadetail': areadetail,
        }

        return render(request, 'searchcar.html', context)

    except:
        pass
    fetchveh = Vehicle.objects.filter(area=Area(id=area), city=City(id=city), state=State(id=state), vendor__is_verified=True)

    statedetail = State.objects.all()
    citydetail = City.objects.all()
    areadetail = Area.objects.all()


    context = {
        'fetchveh': fetchveh,
        'statedetail': statedetail,
        'citydetail': citydetail,
        'areadetail': areadetail,
    }
    return render(request,'searchcar.html', context)




def edituserprofile(request):
    uid = request.session['log_id']
    try:
        userdata = login_table.objects.get(id=uid)

        Owner = False
        if userdata.usertype == "Lessor":
            Owner = True
            print(userdata.usertype)

        context = {
            'userdata': userdata,
            'Owner': Owner,
        }

        return render(request, 'edituserprofilepage.html', context)
    except:
        pass
    return render(request, 'edituserprofilepage.html',)



def updateprofile(request):
    uid = request.session['log_id']
    try:
        userdata = login_table.objects.get(id=uid)

        Owner = False
        if userdata.usertype == "Lessor":
            Owner = True
            print(userdata.usertype)

        context = {
            'userdata': userdata,
            'Owner': Owner,
        }
    except:
        pass

    if request.method == "POST":
        if 'update' in request.POST:
            uname = request.POST.get("name")
            uemail = request.POST.get("email")
            uphone = request.POST.get("phone")
            uaddress = request.POST.get("address")
            udob = request.POST.get("dob")

            # Age validation: Must be at least 18 years old
            if udob:
                try:
                    from datetime import datetime, date
                    birth_date = datetime.strptime(udob, "%Y-%m-%d").date()
                    today = date.today()
                    age = today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
                    if age < 18:
                        messages.error(request, 'You must be at least 18 years old.')
                        return HttpResponseRedirect(request.META.get('HTTP_REFERER') or '/profile')
                except (ValueError, TypeError):
                    messages.error(request, 'Please enter a valid Date of Birth.')
                    return HttpResponseRedirect(request.META.get('HTTP_REFERER') or '/profile')

            userdata.name = uname
            userdata.phone_no = uphone
            userdata.email_id = uemail
            userdata.dob = udob
            userdata.address = uaddress

            if 'profile' in request.FILES:
                pr = request.FILES["profile"]
                userdata.photo = pr
                userdata.save()

                messages.success(request, 'Your profile has been updated successfully.')
                return redirect(index)
            else:
                userdata.photo = userdata.photo
                userdata.save()

                messages.success(request, 'Your profile has been updated successfully.')
                return redirect('/profile')

        elif 'cancel' in request.POST:
            if context.get("store"):
                return redirect('/profile')
            else:
                return redirect('/profile')

    return render(request, "index.html")


from django.http import JsonResponse
from chatbot_agent.agent import get_response
import json

def chatbot(request):
    try:
        uid = request.session['log_id']
        userdata = login_table.objects.get(id=uid)
        if userdata.usertype == "Lessor":
            return redirect('index')
        chat_messages = ChatMessage.objects.filter(user=userdata)
        Owner = False

        context = {
            'userdata': userdata,
            'Owner': Owner,
            'chat_messages': chat_messages
        }
        return render(request, 'chatbot.html', context)
    except KeyError:
        return redirect(login)


def chatbot_api(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        message = data.get('message')
        user_id = request.session.get('log_id')

        if not user_id:
            return JsonResponse({'error': 'User not logged in'}, status=401)

        try:
            user_obj = login_table.objects.get(id=user_id)
            if user_obj.usertype == "Lessor":
                return JsonResponse({'error': 'Chatbot is not available for lessors'}, status=403)
        except login_table.DoesNotExist:
            pass

        if not message:
            return JsonResponse({'error': 'Empty message received'}, status=400)

        response = get_response(user_id, message)
        return JsonResponse({'response': response})

    return JsonResponse({'error': 'Invalid request'}, status=400)


def chatbot_history(request):
    user_id = request.session.get('log_id')
    if not user_id:
        return JsonResponse({'status': 'unauthorized'})

    messages = ChatMessage.objects.filter(user_id=user_id).order_by('created_at')
    history = [{
        'message': msg.message,
        'response': msg.response
    } for msg in messages]

    return JsonResponse({'history': history})
