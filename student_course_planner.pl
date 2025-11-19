%Student_Course_Planner 
%Facts

%student
student(ansak).
student(emma).
student(sam).
student(alex).
student(mary).
student(jake).
student(lucy).
student(mike).
student(sara).

%define courses
%course(subject_name, no.ofcredits)

course(mathematics,2).  %math101 is a course which has 2 credits.
course(physics,3).
course(cs,2).
course(english,2).
course(economics,3).
course(history,2).
course(chemistry,2).
course(biology,2).
course(philosophy,3).
course(art,2).
course(literature,2).
course(commerce,2).
course(accounting,2).
course(finance,2).
course(psychology,3).
course(sociology,3).
course(geography,2).
course(geology,1).
course(astronomy,2).
course(engineering,3).

%define pre-requisite
%prereq(required_subject_name,subject_name)

prereq(mathematics,physics).  %math101 is a prerequisite for physics101
prereq(cs,mathematics).
prereq(cs,physics).
prereq(economics,mathematics).
prereq(history,english).
prereq(chemistry,biology).
prereq(art,history).
prereq(literature,english).
prereq(commerce,economics).
prereq(accouting,commerce).
prereq(finance,economics).
prereq(psychology,sociology).
prereq(geography,history).
prereq(geology,geography).
prereq(astronomy,physics).
prereq(mathematics,engineering).

%define enrollments
%enrolled(student_name, subject_name)

:-dynamic enrolled/2.
% dynamic predicates can be modified during the execution of the program
% using assert and retract operations
enrolled(ansak,cs).
enrolled(ansak,mathematics).        %jason is a student who is already enrolled in mathematics
enrolled(ansak,physics).
enrolled(emma,cs).
enrolled(sam,economics).
enrolled(alex,english).
enrolled(alex,history).
enrolled(mary,biology).
enrolled(mary,chemistry).
enrolled(jake,philosophy).
enrolled(lucy,art).
enrolled(mike,literature).
enrolled(sara,commerce).

%Rules
can_register(Student,Course):- student(Student),course(Course,Credits),
    \+ check_enrolled(Student,Course),
    \+ check_prereq(Student,Course),
    \+ check_credit_limit(Student,Course,Credits).

%rule to check whether the student is not already enrolled in the course
check_enrolled(Student,Course):- enrolled(Student,Course),
    write(Student),write(' cannot register for '),write(Course),
    write(' because already enrolled.').

% rule to check whether the student is enrolled in the prerequisite course
check_prereq(Student,Course):-prereq(Prereq,Course),
    \+ enrolled(Student,Prereq),
    write(Student),write(' cannot register for '),write(Course),
    write(' because they have not completed the prerequisite course '),write(Prereq).

% rule to check whether the total credit is less than the maximum
% credits allowed
check_credit_limit(Student,Course,Credits):-total_credits(Student,TotalCredits),
    \+ TotalCredits+Credits =< 5,
    write(Student),write(' cannot register for '),write(Course),
    write(' because the credit limit exceeds.').


%rule to add the registration after checking can_register.
register(Student,Course):- can_register(Student,Course),assert(enrolled(Student,Course)).

%rule to remove the enrollment
unregister(Student,Course):- retract(enrolled(Student,Course)).

%rule to calculate total credits of a student 
total_credits(Student,TotalCredits):- findall(Credits,(enrolled(Student,Course),
                                      course(Course,Credits)),CreditList),
                                      calculate_totalcredits(CreditList,TotalCredits).

%implementation of calculate_totalcredits
calculate_totalcredits([],0).
calculate_totalcredits([Head|Tail],Sum):-calculate_totalcredits(Tail,TailSum),
    Sum is Head + TailSum.
