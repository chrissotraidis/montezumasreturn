#import "TouchSynthesis.h"

// XCTest's internal event record is needed to give two independent contacts
// separate start and release times. Resolve it at runtime in the test runner.
@interface NSObject (MonteTestTouchSynthesis)
- (instancetype)initForTouchAtPoint:(CGPoint)point offset:(NSTimeInterval)offset;
- (void)liftUpAtOffset:(NSTimeInterval)offset;
- (instancetype)initWithName:(NSString *)name interfaceOrientation:(UIInterfaceOrientation)orientation;
- (void)addPointerEventPath:(id)path;
- (BOOL)synthesizeWithError:(NSError **)error;
@end

NSString *MonteHoldTwoTouches(CGPoint first, NSTimeInterval firstDuration,
                              CGPoint second, NSTimeInterval secondOffset,
                              NSTimeInterval secondDuration,
                              UIInterfaceOrientation orientation) {
#if TARGET_OS_SIMULATOR
    Class pathClass = NSClassFromString(@"XCPointerEventPath");
    Class recordClass = NSClassFromString(@"XCSynthesizedEventRecord");
    if (![pathClass instancesRespondToSelector:@selector(initForTouchAtPoint:offset:)] ||
        ![pathClass instancesRespondToSelector:@selector(liftUpAtOffset:)] ||
        ![recordClass instancesRespondToSelector:@selector(initWithName:interfaceOrientation:)] ||
        ![recordClass instancesRespondToSelector:@selector(addPointerEventPath:)] ||
        ![recordClass instancesRespondToSelector:@selector(synthesizeWithError:)])
        return @"This Xcode does not expose the Simulator test gesture API.";
    id a = [[pathClass alloc] initForTouchAtPoint:first offset:0];
    id b = [[pathClass alloc] initForTouchAtPoint:second offset:secondOffset];
    id record = [[recordClass alloc] initWithName:@"Montezuma two-finger hold"
                            interfaceOrientation:orientation];
    if (!a || !b || !record)
        return @"Could not construct a two-finger gesture.";
    [a liftUpAtOffset:firstDuration];
    [b liftUpAtOffset:secondOffset + secondDuration];
    [record addPointerEventPath:a];
    [record addPointerEventPath:b];
    NSError *error = nil;
    if (![record synthesizeWithError:&error])
        return error.localizedDescription ?: @"XCTest rejected the two-finger gesture.";
    return nil;
#else
    return @"Two-finger synthesis is only supported by this Simulator test runner.";
#endif
}
